// Test-only vite plugin: re-exports the inner pieces of src/lib/kitap-ayar.ts that the app itself does not import
// (exported in the source they would be unused exports for knip).
export const kitapAyarSeam = {
  name: 'kitap-ayar-test-seam',
  enforce: 'pre',
  transform(code, id) {
    if (id.replaceAll('\\', '/').endsWith('/src/lib/kitap-ayar.ts')) {
      return `${code}\nexport { KITAP_AYAR_ANAHTARI, VARSAYILAN_KITAP_AYARI, kitapAyariOku, kitapAyariYaz, unwTemasi };`;
    }
    return undefined;
  },
};
