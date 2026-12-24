/**
 * Small static files served by the Worker itself, so crawlers and browsers asking
 * for them get a real answer instead of a 404. The icon is the same as the
 * website's (web/favicon.svg); keep the two in step.
 */

export const ROBOTS_TXT = `# Confessionnal MCP server. The website is https://confessionnal.org
User-agent: *
Disallow: /mcp
Disallow: /admin
`;

export const FAVICON_SVG = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs><clipPath id="c"><rect x="8" y="8" width="48" height="48"/></clipPath></defs><rect width="64" height="64" rx="6" fill="#1E2230"/><rect x="8" y="8" width="48" height="48" fill="#F4F5F6"/><g clip-path="url(#c)" stroke="#1E2230" stroke-width="3" opacity=".75"><path d="M-8 8 40 56M4 8 52 56M16 8 64 56M28 8 76 56M-20 8 28 56M-32 8 16 56"/><path d="M72 8 24 56M60 8 12 56M48 8 0 56M36 8-12 56M84 8 36 56M96 8 48 56"/></g></svg>`;

const cached = { "cache-control": "public, max-age=86400" };

export function staticResponse(pathname: string): Response | undefined {
	if (pathname === "/robots.txt") {
		return new Response(ROBOTS_TXT, { headers: { "content-type": "text/plain; charset=utf-8", ...cached } });
	}
	if (pathname === "/favicon.ico" || pathname === "/favicon.svg") {
		return new Response(FAVICON_SVG, { headers: { "content-type": "image/svg+xml", ...cached } });
	}
	return undefined;
}
