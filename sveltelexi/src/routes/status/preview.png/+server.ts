import { readFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { env } from '$env/dynamic/private';
import type { RequestHandler } from './$types';

export const GET: RequestHandler = async () => {
	const directory = dirname(env.STATUS_SVG_PATH ?? '/var/lib/demo-status/status.svg');
	try {
		const png = await readFile(join(directory, 'preview.png'));
		return new Response(new Uint8Array(png), {
			headers: {
				'Content-Type': 'image/png',
				'Content-Disposition': 'inline',
				'Content-Length': String(png.length),
				'Cache-Control': 'public, max-age=15'
			}
		});
	} catch (error) {
		if ((error as NodeJS.ErrnoException).code !== 'ENOENT') throw error;
		return new Response('Waiting for the updater', {
			status: 503, headers: { 'Retry-After': '2', 'Cache-Control': 'no-store' }
		});
	}
};
