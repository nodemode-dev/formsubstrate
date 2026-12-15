import { startApp } from './app';
import { takeOldZoom } from './ui/prefs';
import { bootScale, setScale } from './ui/ui-scale';
import { markNativeMenus } from './ui/native-menu';

markNativeMenus();
bootScale();
const carried = takeOldZoom();
if (carried !== null) void setScale(carried);
void startApp();
