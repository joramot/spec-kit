import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'com.eam.app',
  appName: 'EAM',
  webDir: '../frontend/dist',
  server: {
    // In development, point to the Vite dev server for live reload
    // Comment out for production builds
    // url: 'http://192.168.1.x:5173',
    // cleartext: true,
  },
  plugins: {
    // @capacitor-community/barcode-scanner configuration
    BarcodeScanner: {
      // No additional config required for basic scanning
    },
  },
  android: {
    buildOptions: {
      keystorePath: undefined,
      keystoreAlias: undefined,
    },
  },
};

export default config;
