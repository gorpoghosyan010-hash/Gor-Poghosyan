import { NextResponse } from 'next/server';
import { handleUpload, type HandleUploadBody } from '@vercel/blob/client';
import { isAdmin, denyAdmin } from '../../../../../lib/adminAuth';

export const runtime = 'nodejs';
export const dynamic = 'force-dynamic';

// Նկարը բրաուզերից ուղիղ բեռնվում է Vercel Blob, այստեղ միայն թույլտվություն ենք տալիս (միայն ադմինին)
export async function POST(req: Request) {
  if (!isAdmin(req)) return denyAdmin();
  if (!process.env.BLOB_READ_WRITE_TOKEN) return NextResponse.json({ ok: false, error: 'no_blob' }, { status: 503 });
  let body: HandleUploadBody;
  try { body = await req.json(); } catch { return NextResponse.json({ ok: false, error: 'bad_json' }, { status: 400 }); }
  try {
    const res = await handleUpload({
      request: req,
      body,
      onBeforeGenerateToken: async pathname => {
        if (!/^projects\/[a-z0-9]{1,24}\/[\w.-]{1,80}$/i.test(pathname)) throw new Error('bad path');
        return { allowedContentTypes: ['image/jpeg', 'image/webp', 'image/png'], maximumSizeInBytes: 12 * 1024 * 1024, addRandomSuffix: true };
      }
    });
    return NextResponse.json(res);
  } catch (e) {
    console.error('upload', e);
    return NextResponse.json({ ok: false, error: 'upload' }, { status: 400 });
  }
}
