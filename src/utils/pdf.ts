import { getPNGAsync, getResumePdfAsync } from '@/http/api/resume';
import appStore from '@/store';
import { isValidTemplateId } from '@/utils/templateId';

import { saveAs } from 'file-saver'; // 引入 file-saver 库

// 辅助函数：创建并触发下载
const triggerDownload = (blob: any, fileName: any) => {
  // 使用 file-saver 的 saveAs 方法来触发下载
  saveAs(blob, fileName);
};

const ensureExportBlob = (data: Blob, type: string) => {
  if (!(data instanceof Blob) || data.size === 0) {
    throw new Error(`${type}导出结果为空`);
  }
};

const ensureTemplateId = (id?: string) => {
  if (!isValidTemplateId(id)) {
    throw new Error('缺少有效的模板ID，无法导出');
  }
};

// 生成pdf方法
export const exportPdf = async (id?: string, height?: string) => {
  ensureTemplateId(id);
  const { resumeJsonNewStore } = appStore.useResumeJsonNewStore;
  const { pageCount } = appStore.useCreateTemplateStore;
  const fileName = resumeJsonNewStore.TITLE;
  const params = {
    url: `${location.origin}/pdfPreview?id=${id}&&height=${height}`,
    printBackground: true,
    timezone: '',
    margin: '',
    filename: '',
    format: 'A4',
    pageCount: pageCount
  };

  ElMessage.info('正在生成PDF，请稍等...'); // 提示用户生成中

  const pdfData = await getResumePdfAsync(params);
  ensureExportBlob(pdfData, 'PDF');
  const blob = new Blob([pdfData], { type: 'application/pdf' });
  triggerDownload(blob, `${fileName}.pdf`);
  ElMessage.success('下载完成！');
};

// 生成PNG方法
export const exportPNG = async (id?: string, height?: string) => {
  ensureTemplateId(id);
  const { resumeJsonNewStore } = appStore.useResumeJsonNewStore;
  const fileName = resumeJsonNewStore.TITLE;
  const params = {
    url: `${location.origin}/pdfPreview?id=${id}&&height=${height}`,
    format: 'A4'
  };

  const pngData = await getPNGAsync(params);
  ensureExportBlob(pngData, 'PNG');
  const blob = new Blob([pngData], { type: 'image/png' });
  triggerDownload(blob, `${fileName}.png`);
};

// 改版后生成pdf方法
export const exportPdfNew = async (id?: string) => {
  ensureTemplateId(id);
  const { HJNewJsonStore, pageCount } = appStore.useCreateTemplateStore;
  const fileName = HJNewJsonStore.config.title;
  const params = {
    url: `${location.origin}/resumePreview?type=page&id=${id}`,
    printBackground: true,
    timezone: '',
    margin: '',
    filename: '',
    format: 'A4',
    pageCount: pageCount
  };

  const pdfData = await getResumePdfAsync(params);
  ensureExportBlob(pdfData, 'PDF');
  const blob = new Blob([pdfData], { type: 'application/pdf' });
  triggerDownload(blob, `${fileName}.pdf`);
};

// 改版后生成PNG方法
export const exportPNGNew = async (id?: string) => {
  ensureTemplateId(id);
  const { HJNewJsonStore } = appStore.useCreateTemplateStore;
  const fileName = HJNewJsonStore.config.title;
  const params = {
    url: `${location.origin}/resumePreview?type=page&id=${id}`,
    format: 'A4'
  };
  const pngData = await getPNGAsync(params);
  ensureExportBlob(pngData, 'PNG');
  const blob = new Blob([pngData], { type: 'image/png' });
  triggerDownload(blob, `${fileName}.png`);
};

// 返回预览PDF
export const exportPdfPreview = (id?: string) => {
  ensureTemplateId(id);
  const { pageCount } = appStore.useCreateTemplateStore;
  return new Promise(async (resolve) => {
    const params = {
      url: `${location.origin}/resumePreview?type=page&id=${id}`,
      printBackground: true,
      timezone: '',
      margin: '',
      filename: '',
      format: 'A4',
      pageCount: pageCount
    };

    const blob = await getResumePdfAsync(params);
    if (!blob || !(blob instanceof Blob) || blob.size === 0) {
      ElMessage.error('网络过慢，请求超时，请重新尝试导出');
      resolve(null);
      return;
    } else {
      resolve({ blob, pageCount });
      return { blob, pageCount };
    }
  });
};
