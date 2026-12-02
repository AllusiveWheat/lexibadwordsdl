import page from './status.html?raw';
import type { RequestHandler } from './$types';

export const GET: RequestHandler = ({ url }) => {
	const origin = url.origin.replaceAll('&', '&amp;').replaceAll('"', '&quot;');
	return new Response(page.replaceAll('%STATUS_ORIGIN%', () => origin), {
		headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' }
	});
};
