import { z } from "zod";

export const ChatMessageSchema = z.object({
  role: z.enum(["user", "assistant", "system"]),
  content: z.string().min(1).max(8000),
});

export const ChatRequestSchema = z.object({
  message: z.string().min(1).max(8000),
  conversation_id: z.string().uuid().optional().nullable(),
});

export const ChatResponseSchema = z.object({
  conversation_id: z.string().uuid(),
  response: z.string(),
  agents_used: z.array(z.string()),
});

export type ChatRequest = z.infer<typeof ChatRequestSchema>;
export type ChatResponse = z.infer<typeof ChatResponseSchema>;
