"use client";

import { useEffect, useState } from "react";

type DeviceOS =
  "Android" | "iOS" | "Windows" | "macOS" | "Linux" | "Unknown" | string;

interface NavigatorUAData {
  platform?: string;
}

interface NavigatorWithUAData extends Navigator {
  userAgentData?: NavigatorUAData;
}

function useDeviceType(): DeviceOS {
  const [deviceType, setDeviceType] = useState<DeviceOS>("Unknown");

  useEffect(() => {
    const nav = navigator as NavigatorWithUAData;

    const resolveDeviceType = (): DeviceOS => {
      const platform = nav?.userAgentData?.platform;
      if (platform) {
        return platform;
      }

      const userAgent = nav.userAgent || "";

      if (/android/i.test(userAgent)) {
        return "Android";
      } else if (/iPad|iPhone|iPod/.test(userAgent)) {
        return "iOS";
      } else if (/Win/i.test(userAgent)) {
        return "Windows";
      } else if (/Mac/i.test(userAgent)) {
        return "macOS";
      } else if (/Linux/i.test(userAgent)) {
        return "Linux";
      }

      return "Unknown";
    };

    const detected = resolveDeviceType();
    queueMicrotask(() => setDeviceType(detected));
  }, []);

  return deviceType;
}

export default useDeviceType;
