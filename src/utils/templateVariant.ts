import { cloneDeep } from 'lodash';
import IRESUMEJSON from '@/interface/resume';

type TemplateVariant = {
  themeColor: string;
  titleColor: string;
  titleBackground: string;
  textColor: string;
  secondTitleColor: string;
  firstTitleFontSize: string;
  secondTitleFontSize: string;
  textFontSize: string;
  textFontWeight: number;
  secondTitleWeight: number;
  pLeftRight: string;
  modelMarginBottom: string;
  resumeBackgroundCom: string;
};

const templateVariants: TemplateVariant[] = [
  {
    themeColor: '#1f7a8c',
    titleColor: '#ffffff',
    titleBackground: '#1f7a8c',
    textColor: '#4b5563',
    secondTitleColor: '#1f7a8c',
    firstTitleFontSize: '22px',
    secondTitleFontSize: '15px',
    textFontSize: '14px',
    textFontWeight: 500,
    secondTitleWeight: 700,
    pLeftRight: '40px',
    modelMarginBottom: '38px',
    resumeBackgroundCom: 'RESUME_BACKGROUND_DEFAULT'
  },
  {
    themeColor: '#355070',
    titleColor: '#ffffff',
    titleBackground: '#355070',
    textColor: '#334155',
    secondTitleColor: '#355070',
    firstTitleFontSize: '20px',
    secondTitleFontSize: '14px',
    textFontSize: '13px',
    textFontWeight: 500,
    secondTitleWeight: 600,
    pLeftRight: '36px',
    modelMarginBottom: '32px',
    resumeBackgroundCom: 'RESUME_BACKGROUND_1'
  },
  {
    themeColor: '#bc4749',
    titleColor: '#ffffff',
    titleBackground: '#bc4749',
    textColor: '#57534e',
    secondTitleColor: '#9f2a2d',
    firstTitleFontSize: '24px',
    secondTitleFontSize: '15px',
    textFontSize: '14px',
    textFontWeight: 500,
    secondTitleWeight: 700,
    pLeftRight: '44px',
    modelMarginBottom: '40px',
    resumeBackgroundCom: 'RESUME_BACKGROUND_2'
  },
  {
    themeColor: '#6d597a',
    titleColor: '#ffffff',
    titleBackground: '#6d597a',
    textColor: '#475569',
    secondTitleColor: '#6d597a',
    firstTitleFontSize: '21px',
    secondTitleFontSize: '14px',
    textFontSize: '14px',
    textFontWeight: 500,
    secondTitleWeight: 700,
    pLeftRight: '38px',
    modelMarginBottom: '36px',
    resumeBackgroundCom: 'RESUME_BACKGROUND_DEFAULT'
  },
  {
    themeColor: '#2d6a4f',
    titleColor: '#ffffff',
    titleBackground: '#2d6a4f',
    textColor: '#3f3f46',
    secondTitleColor: '#2d6a4f',
    firstTitleFontSize: '22px',
    secondTitleFontSize: '15px',
    textFontSize: '14px',
    textFontWeight: 500,
    secondTitleWeight: 700,
    pLeftRight: '42px',
    modelMarginBottom: '34px',
    resumeBackgroundCom: 'RESUME_BACKGROUND_1'
  },
  {
    themeColor: '#8d5524',
    titleColor: '#ffffff',
    titleBackground: '#8d5524',
    textColor: '#44403c',
    secondTitleColor: '#8d5524',
    firstTitleFontSize: '21px',
    secondTitleFontSize: '14px',
    textFontSize: '13px',
    textFontWeight: 500,
    secondTitleWeight: 600,
    pLeftRight: '34px',
    modelMarginBottom: '30px',
    resumeBackgroundCom: 'RESUME_BACKGROUND_2'
  }
];

function hashTemplateId(templateId: string) {
  return templateId.split('').reduce((sum, char) => sum + char.charCodeAt(0), 0);
}

export function applyTemplateVariant(
  template: IRESUMEJSON,
  templateId: string,
  templateName?: string
): IRESUMEJSON {
  const next = cloneDeep(template);
  const variant = templateVariants[hashTemplateId(templateId) % templateVariants.length];

  next.ID = templateId;
  next.NAME = templateName || next.NAME;
  next.TITLE = templateName || next.TITLE;
  next.GLOBAL_STYLE = {
    ...next.GLOBAL_STYLE,
    themeColor: variant.themeColor,
    firstTitleFontSize: variant.firstTitleFontSize,
    secondTitleFontSize: variant.secondTitleFontSize,
    textFontSize: variant.textFontSize,
    secondTitleColor: variant.secondTitleColor,
    textFontColor: variant.textColor,
    secondTitleWeight: variant.secondTitleWeight,
    textFontWeight: variant.textFontWeight,
    pLeftRight: variant.pLeftRight,
    modelMarginBottom: variant.modelMarginBottom,
    resumeBackgroundCom: variant.resumeBackgroundCom
  };

  next.COMPONENTS = (next.COMPONENTS || []).map((component: any, index: number) => {
    const style = {
      ...(component.style || {})
    };

    style.themeColor = variant.themeColor;
    style.textColor = variant.textColor;
    style.titleColor = variant.secondTitleColor;
    style.backgroundColor = component.model === 'RESUME_TITLE' ? variant.titleBackground : '';
    style.titleFontSize = component.model === 'RESUME_TITLE' ? '32px' : style.titleFontSize;
    style.titleFontWeight = component.model === 'RESUME_TITLE' ? 600 : style.titleFontWeight;
    style.firstTitleFontSize = variant.firstTitleFontSize;
    style.textFontSize = variant.textFontSize;
    style.textFontWeight = variant.textFontWeight;
    style.pLeftRight = variant.pLeftRight;
    style.mBottom = component.model === 'RESUME_TITLE' ? '28px' : variant.modelMarginBottom;

    if (component.model === 'RESUME_TITLE') {
      style.textColor = variant.titleColor;
      style.titleColor = variant.titleColor;
    }

    if (index % 2 === 1 && component.model !== 'RESUME_TITLE') {
      style.mTop = '4px';
    }

    return {
      ...component,
      style
    };
  });

  return next;
}
