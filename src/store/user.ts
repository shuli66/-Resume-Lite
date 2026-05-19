import { defineStore } from 'pinia';

export const useUserInfoStore = defineStore('userInfoStore', () => {
  const userInfo = ref<any>({
    name: '本地用户',
    email: 'local@user.com',
    isAllFree: true
  });

  const userIntegralInfo = ref<any>({
    integral: 0,
    isattendance: false
  });

  function saveUserInfo(userInfoObj: any) {
    userInfo.value = userInfoObj;
  }

  function saveIntegralInfo(integalInfo: any) {
    userIntegralInfo.value = integalInfo;
  }

  async function getAndUpdateUserInfo() {
    // 本地模式不需要查询用户信息
  }

  async function getUserIntegralTotal() {
    // 本地模式不需要查询积分
  }

  return {
    userInfo,
    userIntegralInfo,
    saveUserInfo,
    saveIntegralInfo,
    getAndUpdateUserInfo,
    getUserIntegralTotal
  };
});
