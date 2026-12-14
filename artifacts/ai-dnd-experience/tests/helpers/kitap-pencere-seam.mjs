// Test-only vite plugin: the settings sheet's window and its switches are Radix parts that need more of a browser than
// helpers/mini-belge.mjs has (focus scope, scroll lock, form lookup). Plain stand-ins with the same props take their
// place, so a test can open and close the sheet; what the sheet holds stays the app's own code.
export const kitapPencereSeam = {
  name: 'kitap-pencere-test-seam',
  enforce: 'pre',
  transform(code, id) {
    if (!id.replaceAll('\\', '/').endsWith('/src/components/kitap/kontroller.tsx')) return undefined;
    const govde = code.replace('export function Pencere(', 'function RadixPencere(').replace('export function Anahtar(', 'function RadixAnahtar(');
    if (!govde.includes('function RadixPencere(') || !govde.includes('function RadixAnahtar(')) throw new Error('kitap-pencere-seam: Pencere or Anahtar moved');
    return `${govde}
export function Pencere({ acik, degisince, baslik, children }: { acik: boolean; degisince: (v: boolean) => void; baslik: string; className?: string; kapaninca?: (olay: Event) => void; children: ReactNode }) {
  return acik ? <div role="dialog" aria-label={baslik}><button type="button" data-testid="pencere-kapat" onClick={() => degisince(false)}>Kapat</button>{children}</div> : null;
}
export function Anahtar({ etiket }: { etiket: string; acik: boolean; degisince: (v: boolean) => void; disabled?: boolean }) { return <span>{etiket}</span>; }
`;
  },
};
