/** Ephemeral consent only; pending-action owns the immutable submitted command. */
export function createQuickenedIntent() {
  let key = ''; let available = false; let blocked = true; let selected = false;
  return {
    get selected() { return selected; },
    sync(next: { key: string; available: boolean; blocked: boolean }) {
      if (key !== next.key || !next.available || next.blocked) selected = false;
      key = next.key; available = next.available; blocked = next.blocked;
    },
    choose(value: boolean) { selected = value === true && available && !blocked; },
  };
}
