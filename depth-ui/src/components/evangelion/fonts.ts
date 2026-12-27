/**
 * Vite adaptation of the EVA-UI fonts module.
 *
 * Upstream loads the faces with next/font/google. This project uses Vite, so
 * the faces load from Google Fonts via a <link> in index.html, and the
 * --eva-* CSS variables the stylesheets read are defined in fonts.css under
 * the .eva-fonts class. EvaShell applies evaFontVariables (this class) to the
 * eva-root element, so keep the variable names in sync with fonts.css.
 */
import './fonts.css';

export const evaFontVariables = 'eva-fonts';
