import { createHash } from 'node:crypto';
import { readFileSync, statSync } from 'node:fs';
import { env } from '$env/dynamic/private';
import type { RequestHandler } from './$types';

const viewers = new Set<() => void>();
const headers = {
	'Content-Type': 'text/event-stream',
	'Cache-Control': 'no-store, no-transform',
	'X-Accel-Buffering': 'no'
};
const heartbeat = Buffer.from(': keepalive\n\n');
let timer: ReturnType<typeof setInterval>;
let fileVersion = '';
let latest: { id: string; event: Buffer } | undefined;
let lastError: string | undefined;

function checkForNewFrame() {
	const path = env.STATUS_SVG_PATH ?? '/var/lib/demo-status/status.svg';
	try {
		const stat = statSync(path, { bigint: true, throwIfNoEntry: false });
		if (!stat) return;
		const version = `${stat.ino}:${stat.mtimeNs}:${stat.size}`;
		if (version === fileVersion) return;

		const svg = readFileSync(path);
		const id = createHash('sha256').update(svg).digest('hex');
		fileVersion = version;
		lastError = undefined;
		if (id === latest?.id) return;

		latest = { id, event: Buffer.from(`id: ${id}\ndata: ${svg.toString('base64')}\n\n`) };
		for (const send of viewers) send();
	} catch (error) {
		const message = String(error);
		if (message !== lastError) console.error('Reading updater status:', message);
		lastError = message;
	}
}

export const HEAD: RequestHandler = () => new Response(null, { headers });

export const GET: RequestHandler = ({ request }) => {
	let sent = request.headers.get('last-event-id');
	let keepalive: ReturnType<typeof setInterval>;
	let controller: ReadableStreamDefaultController<Uint8Array>;

	function sendLatest() {
		if (latest && latest.id !== sent && (controller.desiredSize ?? 0) > 0) {
			controller.enqueue(latest.event);
			sent = latest.id;
		}
	}

	const stream = new ReadableStream<Uint8Array>({
		start(output) {
			controller = output;
			controller.enqueue(heartbeat);
			viewers.add(sendLatest);
			if (viewers.size === 1) {
				checkForNewFrame();
				timer = setInterval(checkForNewFrame, 250);
			}
			keepalive = setInterval(() => {
				if ((controller.desiredSize ?? 0) > 0) controller.enqueue(heartbeat);
			}, 15_000);
		},
		pull: sendLatest,
		cancel() {
			clearInterval(keepalive);
			viewers.delete(sendLatest);
			if (viewers.size === 0) {
				clearInterval(timer);
				fileVersion = '';
				latest = undefined;
			}
		}
	});
	return new Response(stream, { headers });
};
