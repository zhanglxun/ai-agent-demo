declare module 'marked-terminal' {
  import { Renderer } from 'marked';

  interface TerminalRendererOptions {
    codespan?: (text: string) => string;
    code?: (text: string) => string;
    heading?: (text: string) => string;
    link?: (href: string, title: string, text: string) => string;
    list?: (text: string) => string;
    paragraph?: (text: string) => string;
  }

  class TerminalRenderer extends Renderer {
    constructor(options?: TerminalRendererOptions);
  }

  export = TerminalRenderer;
}