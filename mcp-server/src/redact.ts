/**
 * Best-effort redaction applied to every piece of text before it is stored.
 * It is a first line of defence only: nothing is published without a human review.
 */
const PATTERNS: Array<[RegExp, string]> = [
	// Email addresses
	[/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/g, "[email]"],
	// Things that look like API keys or tokens (long runs of key-like characters)
	[/\b(?:sk|pk|ghp|gho|xox[abp]|AKIA)[-_A-Za-z0-9]{12,}\b/g, "[secret]"],
	[/\b[A-Za-z0-9_-]{32,}\b/g, "[secret]"],
	// URLs (may carry tokens or identify people)
	[/https?:\/\/\S+/g, "[url]"],
	// IBAN-like account numbers
	[/\b[A-Z]{2}\d{2}(?:\s?[A-Z0-9]{4}){3,7}\b/g, "[account]"],
	// Phone numbers and other long digit sequences (7+ digits, optional separators)
	[/\+?\d(?:[\s.-]?\d){6,}/g, "[number]"],
];

export function redact(text: string): string {
	let out = text;
	for (const [pattern, replacement] of PATTERNS) {
		out = out.replace(pattern, replacement);
	}
	return out.trim();
}
