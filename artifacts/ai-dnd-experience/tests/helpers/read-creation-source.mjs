import { readdirSync, readFileSync } from 'node:fs';

const componentsDir = new URL('../../src/components/', import.meta.url);
const stepsDir = new URL('creation-steps/', componentsDir);

/** character-creation-screen.tsx plus the step components split out of it under src/components/creation-steps/, as one source text. */
export function readCreationSource() {
  const parts = [readFileSync(new URL('character-creation-screen.tsx', componentsDir), 'utf8')];
  for (const name of readdirSync(stepsDir).filter((file) => file.endsWith('.tsx')).sort()) {
    parts.push(readFileSync(new URL(name, stepsDir), 'utf8'));
  }
  return parts.join('\n');
}
