import { startApp } from './app';
import { takeOldZoom } from './ui/prefs';
import { bootScale, setScale } from './ui/ui-scale';
import { hideBrowserMenu } from './ui/browser-menu';
import { markNativeMenus } from './ui/native-menu';
import { applyPlatform } from './io/android';
import { followKeyboard } from './ui/typing';
import { fingerSeams } from './ui/finger-seams';

hideBrowserMenu();
applyPlatform();
followKeyboard();
fingerSeams();
markNativeMenus();
bootScale();
const carried = takeOldZoom();
if (carried !== null) void setScale(carried);
void startApp();
