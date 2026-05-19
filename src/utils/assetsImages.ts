// Non-core helper for legacy pages that need arbitrary assets/images lookup.
// Keep this out of common.ts so core resume pages do not eagerly bundle every image.
const imageModules = import.meta.glob('/src/assets/images/**/*', {
  query: '?url',
  import: 'default',
  eager: true
});

export const getAssetsImagesFile = (url: string): string => {
  const imagePath = `/src/assets/images/${url}`;
  return typeof imageModules[imagePath] === 'string' ? imageModules[imagePath] : '';
};
