"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.BaseTool = exports.BaseLLM = void 0;
class BaseLLM {
}
exports.BaseLLM = BaseLLM;
class BaseTool {
    toOpenAISchema() {
        return {
            type: 'function',
            function: {
                name: this.name,
                description: this.description,
                parameters: this.parameters
            }
        };
    }
}
exports.BaseTool = BaseTool;
//# sourceMappingURL=base.js.map