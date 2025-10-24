import { BaseTool } from '../models/base';
import { ToolResult } from '../models/types';
export declare class CalculatorTool extends BaseTool {
    name: string;
    description: string;
    parameters: {
        type: string;
        properties: {
            expression: {
                type: string;
                description: string;
            };
        };
        required: string[];
    };
    execute(args: {
        expression: string;
    }): Promise<ToolResult>;
}
export declare class WebSearchTool extends BaseTool {
    name: string;
    description: string;
    parameters: {
        type: string;
        properties: {
            query: {
                type: string;
                description: string;
            };
            num_results: {
                type: string;
                description: string;
                default: number;
            };
        };
        required: string[];
    };
    execute(args: {
        query: string;
        num_results?: number;
    }): Promise<ToolResult>;
}
export declare class WeatherTool extends BaseTool {
    name: string;
    description: string;
    parameters: {
        type: string;
        properties: {
            city: {
                type: string;
                description: string;
            };
        };
        required: string[];
    };
    execute(args: {
        city: string;
    }): Promise<ToolResult>;
}
export declare class DateTimeTool extends BaseTool {
    name: string;
    description: string;
    parameters: {
        type: string;
        properties: {
            operation: {
                type: string;
                enum: string[];
                description: string;
            };
            format: {
                type: string;
                description: string;
            };
            calculation: {
                type: string;
                description: string;
            };
        };
        required: string[];
    };
    execute(args: {
        operation: string;
        format?: string;
        calculation?: string;
    }): Promise<ToolResult>;
}
export declare class TextProcessingTool extends BaseTool {
    name: string;
    description: string;
    parameters: {
        type: string;
        properties: {
            text: {
                type: string;
                description: string;
            };
            operation: {
                type: string;
                enum: string[];
                description: string;
            };
        };
        required: string[];
    };
    execute(args: {
        text: string;
        operation: string;
    }): Promise<ToolResult>;
}
//# sourceMappingURL=index.d.ts.map