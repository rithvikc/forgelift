// Vercel serverless function: POST /api/lead
// Same pipeline as the other Impressd lead sites:
// 1) saves the lead as JSON in the private Vercel Blob store (leads/<site>/<YYYY-MM>/<timestamp>.json)
// 2) emails it via Resend.
// Succeeds if either step works, so a lead is never lost to a single failure.
// Env: BLOB_READ_WRITE_TOKEN, RESEND_API_KEY, LEAD_TO (default hello@impressd.co), LEAD_FROM (sender address),
//      HEALTHCHECK_TOKEN (optional, enables the pipeline self-test)
const crypto = require('crypto');

const SITE = 'forgelifts.com.au';
const SITE_NAME = 'Forge Lift Forklifts';
const FIELDS = [
  ['form', 'Form'], ['service', 'Service'], ['equipment', 'Equipment'], ['capacity', 'Capacity'],
  ['duration', 'Duration'], ['name', 'Name'], ['company', 'Company'], ['phone', 'Phone'],
  ['email', 'Email'], ['suburb', 'Suburb / postcode'], ['message', 'Details'], ['page', 'Page'],
];

const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const clip = (s, n = 2000) => String(s ?? '').trim().slice(0, n);

async function readBody(req) {
  if (req.body && typeof req.body === 'object') return req.body;
  if (typeof req.body === 'string') { try { return JSON.parse(req.body); } catch { return Object.fromEntries(new URLSearchParams(req.body)); } }
  const chunks = []; for await (const c of req) chunks.push(c);
  const raw = Buffer.concat(chunks).toString('utf8');
  try { return JSON.parse(raw); } catch { return Object.fromEntries(new URLSearchParams(raw)); }
}

async function saveBlob(lead) {
  if (!process.env.BLOB_READ_WRITE_TOKEN) throw new Error('BLOB_READ_WRITE_TOKEN not set');
  const { put } = require('@vercel/blob');
  const d = new Date(lead.receivedAt);
  const month = d.toISOString().slice(0, 7);
  const key = `leads/${SITE}/${month}/${d.toISOString().replace(/[:.]/g, '-')}-${lead.id.slice(0, 8)}.json`;
  const r = await put(key, JSON.stringify(lead, null, 2), { access: 'private', contentType: 'application/json', addRandomSuffix: false });
  return r.pathname || key;
}

async function sendEmail(lead, { test = false } = {}) {
  const key = process.env.RESEND_API_KEY;
  if (!key) throw new Error('RESEND_API_KEY not set');
  const to = (process.env.LEAD_TO || 'hello@impressd.co').split(',').map((s) => s.trim()).filter(Boolean);
  const from = process.env.LEAD_FROM;
  if (!from) throw new Error('LEAD_FROM not set');
  const who = lead.name || lead.phone || lead.email || 'Website visitor';
  const subject = `${test ? '[TEST] ' : ''}New lead: ${SITE_NAME} – ${lead.service || lead.form || 'Enquiry'} – ${who}`;
  const rows = FIELDS.filter(([k]) => lead[k]).map(([k, label]) =>
    `<tr><td style="padding:6px 12px 6px 0;color:#5D6472;vertical-align:top;white-space:nowrap">${label}</td><td style="padding:6px 0;color:#111827"><strong>${esc(lead[k]).replace(/\n/g, '<br>')}</strong></td></tr>`).join('');
  const html = `<div style="font-family:Arial,sans-serif;font-size:15px;max-width:560px">
    <h2 style="margin:0 0 4px;color:#1B3058">New lead from ${SITE_NAME}</h2>
    <p style="margin:0 0 16px;color:#5D6472">${esc(SITE)} · ${new Date(lead.receivedAt).toLocaleString('en-AU', { timeZone: 'Australia/Melbourne' })}</p>
    <table style="border-collapse:collapse">${rows}</table>
    ${lead.phone ? `<p style="margin-top:20px"><a href="tel:${esc(lead.phone.replace(/[^\d+]/g, ''))}" style="background:#D42020;color:#fff;padding:10px 18px;border-radius:6px;text-decoration:none;font-weight:bold">Call ${esc(lead.phone)}</a></p>` : ''}
  </div>`;
  const text = FIELDS.filter(([k]) => lead[k]).map(([k, label]) => `${label}: ${lead[k]}`).join('\n');
  const r = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: `Bearer ${key}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ from, to, subject, html, text, ...(lead.email ? { reply_to: lead.email } : {}) }),
  });
  if (!r.ok) throw new Error(`Resend ${r.status}: ${(await r.text()).slice(0, 300)}`);
  return (await r.json()).id;
}

module.exports = async function handler(req, res) {
  if (req.method !== 'POST') { res.setHeader('Allow', 'POST'); return res.status(405).json({ ok: false, error: 'Method not allowed' }); }
  const b = await readBody(req);

  // Pipeline self-test: Blob write + email, then removes its own Blob entry.
  if (process.env.HEALTHCHECK_TOKEN && b.healthcheck && b.healthcheck === process.env.HEALTHCHECK_TOKEN) {
    const lead = { id: crypto.randomUUID(), receivedAt: new Date().toISOString(), form: 'healthcheck', name: 'Health check', site: SITE };
    const out = { ok: false, blob: null, email: null };
    try { const p = await saveBlob(lead); out.blob = 'ok'; try { const { del } = require('@vercel/blob'); await del(p); } catch {} } catch (e) { out.blob = String(e.message || e); }
    try { await sendEmail(lead, { test: true }); out.email = 'ok'; } catch (e) { out.email = String(e.message || e); }
    out.ok = out.blob === 'ok' && out.email === 'ok';
    return res.status(out.ok ? 200 : 500).json(out);
  }

  // Spam honeypot: real visitors never fill the hidden "website" field.
  if (b.website) return res.status(200).json({ ok: true });

  const lead = { id: crypto.randomUUID(), receivedAt: new Date().toISOString(), site: SITE };
  for (const [k] of FIELDS) if (b[k]) lead[k] = clip(b[k], k === 'message' ? 4000 : 300);
  lead.test = b.test === true || b.test === 'true' || undefined;
  lead.userAgent = clip(req.headers['user-agent'], 300);
  lead.ip = clip((req.headers['x-forwarded-for'] || '').split(',')[0], 60);

  if (!lead.phone && !lead.email) return res.status(400).json({ ok: false, error: 'Phone or email is required' });

  const [blob, email] = await Promise.allSettled([saveBlob(lead), sendEmail(lead, { test: !!lead.test })]);
  if (blob.status === 'rejected') console.error('lead blob failed', lead.id, blob.reason?.message || blob.reason);
  if (email.status === 'rejected') console.error('lead email failed', lead.id, email.reason?.message || email.reason);
  const ok = blob.status === 'fulfilled' || email.status === 'fulfilled';
  return res.status(ok ? 200 : 500).json({ ok, id: lead.id, saved: blob.status === 'fulfilled', emailed: email.status === 'fulfilled' });
};
