import CONFIG from '@/config';

const HTTP_URL_RE = /^https?:\/\//i;

export const isUploadedFileUrl = (url?: string | null) => {
  return !!url && (HTTP_URL_RE.test(url) || url.startsWith('/static/'));
};

export const resolveFileUrl = (url?: string | null) => {
  if (!url) {
    return '';
  }
  const normalizedUrl = url.replace(/\\/g, '/');
  if (HTTP_URL_RE.test(normalizedUrl)) {
    return normalizedUrl;
  }
  if (normalizedUrl.startsWith('/static/')) {
    return `${CONFIG.serverAddress}${normalizedUrl}`;
  }
  if (normalizedUrl.startsWith('static/') || normalizedUrl.startsWith('uploads/')) {
    return `${CONFIG.serverAddress}/${normalizedUrl}`;
  }
  return normalizedUrl;
};
