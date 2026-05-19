import { defineStore } from 'pinia';

export const useTokenStore = defineStore('tokenStore', () => {
  const token = ref<string>('local-mode');
  function saveToken(tokenStr: string) {
    token.value = tokenStr;
  }
  return {
    token,
    saveToken
  };
});
