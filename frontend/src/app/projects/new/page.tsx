"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { api, apiError } from "@/lib/api";
import { toast } from "@/store/toastStore";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";

const schema = z.object({
  customer_name: z.string().min(1, "Customer name is required"),
  customer_email: z.string().email("Invalid email").optional().or(z.literal("")),
  address: z.string().min(5, "Enter a full address"),
  notes: z.string().optional(),
});
type FormData = z.infer<typeof schema>;

export default function NewProjectPage() {
  const router = useRouter();
  const [submitting, setSubmitting] = useState(false);
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<FormData>({ resolver: zodResolver(schema) });

  const onSubmit = async (data: FormData) => {
    setSubmitting(true);
    try {
      const payload = { ...data, customer_email: data.customer_email || undefined };
      const { data: project } = await api.post("/projects", payload);
      toast.success("Project created");
      router.push(`/projects/${project.id}/design`);
    } catch (e) {
      toast.error(apiError(e));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="mx-auto max-w-2xl px-8 py-8">
      <h1 className="mb-6 text-2xl font-semibold text-ink">New Project</h1>
      <Card>
        <CardHeader>
          <h2 className="font-medium text-ink">Customer & Property</h2>
        </CardHeader>
        <CardBody>
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <Input label="Customer name" error={errors.customer_name?.message} {...register("customer_name")} />
            <Input
              label="Customer email (optional)"
              type="email"
              error={errors.customer_email?.message}
              {...register("customer_email")}
            />
            <Input
              label="Property address"
              placeholder="123 Main St, Austin, TX 78701"
              error={errors.address?.message}
              {...register("address")}
            />
            <div>
              <label className="mb-1 block text-sm font-medium text-ink">Notes (optional)</label>
              <textarea
                rows={3}
                className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none focus:border-solar focus:ring-1 focus:ring-solar"
                {...register("notes")}
              />
            </div>
            <div className="flex justify-end gap-3">
              <Button type="button" variant="outline" onClick={() => router.back()}>
                Cancel
              </Button>
              <Button type="submit" loading={submitting}>
                Create & Design
              </Button>
            </div>
          </form>
        </CardBody>
      </Card>
    </div>
  );
}
