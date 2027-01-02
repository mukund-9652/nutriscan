import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'com.nutriscan.app',
  appName: 'NutriScan',
  webDir: 'www',
  backgroundColor: '#101614',
  plugins: {
    LocalNotifications: { smallIcon: 'ic_notification', iconColor: '#6FD6A0' },
  },
};

export default config;
