export const getTemplateId = (template: any): string => {
  const rawId = template?.ID || template?._id || template?.id || '';
  if (typeof rawId === 'string') {
    return rawId;
  }
  return rawId?.$oid || '';
};

export const isValidTemplateId = (id?: string | null): id is string => {
  return !!id && id !== '{id}' && id !== 'undefined' && id !== 'null';
};
