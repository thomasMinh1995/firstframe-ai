// Only format system copy from older responses. Authored text and quotes stay verbatim.
export function systemMessage(text: string) {
  return text.replace(/(^|[^\p{L}\p{M}\p{N}_])(?:First[Ff]rame )?AI(?![\p{L}\p{M}\p{N}_])/gu, "$1Firstframe");
}
