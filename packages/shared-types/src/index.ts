import { z } from "zod";

export const UserRegisterSchema = z.object({
  email: z.string().email(),
  password: z.string().min(8).max(128),
  full_name: z.string().max(255).optional().nullable(),
});

export const UserLoginSchema = z.object({
  email: z.string().email(),
  password: z.string().min(1).max(128),
});

export const TokenResponseSchema = z.object({
  access_token: z.string(),
  refresh_token: z.string(),
  token_type: z.literal("bearer").or(z.string()),
});

export const UserPublicSchema = z.object({
  id: z.string().uuid(),
  email: z.string().email(),
  full_name: z.string().nullable().optional(),
  is_active: z.boolean(),
  onboarding_completed: z.boolean(),
  created_at: z.string(),
});

export type UserRegister = z.infer<typeof UserRegisterSchema>;
export type UserLogin = z.infer<typeof UserLoginSchema>;
export type TokenResponse = z.infer<typeof TokenResponseSchema>;
export type UserPublic = z.infer<typeof UserPublicSchema>;

export * from "./profile";
export * from "./exercise";
export * from "./nutrition";
export * from "./chat";
export * from "./progress";
