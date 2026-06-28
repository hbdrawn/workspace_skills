/**
 * @tencent/docs-docx2html — Pure TypeScript implementation
 *
 * High-performance DOCX to semantic HTML converter.
 * Replaces the Rust NAPI-RS native addon with a pure TS solution.
 */
import type { ConvertResult } from './types.js';
/**
 * Convert a DOCX buffer to semantic HTML.
 *
 * @param buffer - The raw .docx file bytes
 * @param imageBaseUrl - Optional base URL for image src attributes
 * @returns { html: string, images: Array<{ filename: string, data: Buffer }> }
 */
export declare function convertDocx(buffer: Buffer, imageBaseUrl?: string): Promise<ConvertResult>;
/**
 * Synchronous version of convertDocx for backward compatibility.
 * Uses JSZip's async API internally but wraps in a sync-compatible pattern.
 */
export { convertDocx as convertDocxAsync };
/** Get the version for diagnostics. */
export declare function nativeVersion(): string;
export type { ConvertResult, DocNode, ConvertContext } from './types.js';
//# sourceMappingURL=index.d.ts.map