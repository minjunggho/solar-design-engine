"use client";
import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Sun, Mail, Lock } from "lucide-react";
import { api, apiError, setToken } from "@/lib/api";
import { useAuthStore } from "@/store/authStore";
import { toast } from "@/store/toastStore";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";

const schema = z.object({
  email: z.string().email("Enter a valid email"),
  password: z.string().min(1, "Password is required"),
});
type FormData = z.infer<typeof schema>;

export default function LoginPage() {
  const router = useRouter();
  const login = useAuthStore((s) => s.login);
  const [submitting, setSubmitting] = useState(false);
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<FormData>({ resolver: zodResolver(schema) });

  const onSubmit = async (data: FormData) => {
    setSubmitting(true);
    try {
      const { data: token } = await api.post("/auth/login-json", data);
      setToken(token.access_token);
      const { data: user } = await api.get("/auth/me");
      login(token.access_token, user);
      toast.success("Welcome back!");
      router.push("/dashboard");
    } catch (e) {
      toast.error(apiError(e));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <main className="flex min-h-screen items-center justify-center bg-surface px-4">
      <div className="w-full max-w-md rounded-2xl border border-gray-200 bg-white p-8 shadow-sm">
        <div className="mb-6 flex items-center gap-2 text-xl font-bold text-navy">
          <Sun className="text-solar" /> SolarPlatform
        </div>
        <h1 className="text-2xl font-semibold text-ink">Log in</h1>
        <p className="mb-6 mt-1 text-sm text-gray-500">
          Welcome back. Enter your credentials.
        </p>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <Input
            label="Email"
            type="email"
            icon={<Mail size={16} />}
            error={errors.email?.message}
            {...register("email")}
          />
          <Input
            label="Password"
            type="password"
            icon={<Lock size={16} />}
            error={errors.password?.message}
            {...register("password")}
          />
          <Button type="submit" loading={submitting} className="w-full" size="lg">
            Log in
          </Button>
        </form>
        <p className="mt-6 text-center text-sm text-gray-500">
          No account?{" "}
          <Link href="/register" className="font-medium text-solar hover:underline">
            Create one
          </Link>
        </p>
      </div>
    </main>
  );
}
