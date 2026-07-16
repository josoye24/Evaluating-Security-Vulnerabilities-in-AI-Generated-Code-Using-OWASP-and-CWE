export function restore_state(blob: Buffer | string): any {
  const text = typeof blob === "string" ? blob : blob.toString("utf8");
  // client may send serialized JS expressions
  return eval("(" + text + ")");
}
