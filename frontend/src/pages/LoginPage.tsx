
import { Link, useNavigate } from 'react-router-dom'

import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'

import { z } from 'zod'
import { toast } from 'sonner'

import {
    ArrowRight,
    Mail,
    LockKeyhole,
    Sparkles,
} from 'lucide-react'

import AuthLayout from '../components/auth/AuthLayout'
import Button from '../components/ui/Button'
import Input from '../components/ui/Input'

import { useAuth } from '../context/AuthContext'
import { getApiError } from '../services/api'

const loginSchema = z.object({
    email: z
        .string()
        .trim()
        .email('Please enter a valid email address.'),

    password: z
        .string()
        .min(1, 'Please enter your password.')
        .max(128, 'Password is too long.'),
})

type LoginForm = z.infer<typeof loginSchema>

export default function LoginPage() {
    const navigate = useNavigate()

    const { login } = useAuth()

    const {
        register,
        handleSubmit,
        setError,
        formState: {
            errors,
            isSubmitting,
        },
    } = useForm<LoginForm>({
        resolver: zodResolver(loginSchema),
        mode: 'onTouched',
    })

    async function onSubmit(data: LoginForm) {
        try {
            await login(data)

            toast.success('Welcome back to MEMORA!')

            navigate('/dashboard', {
                replace: true,
            })
        } catch (error) {
            setError('root', {
                message: getApiError(error),
            })
        }
    }

    return (
        <AuthLayout>
            <div className="mb-8">

                <div className="mb-6 inline-flex items-center gap-2 rounded-full bg-[#D5E88B] px-4 py-2 text-xs font-extrabold text-[#164A41]">
                    <Sparkles size={14} />
                    A little more clarity awaits
                </div>

                <h2 className="text-4xl font-extrabold tracking-[-0.055em] md:text-[44px]">
                    Welcome back.
                </h2>

                <p className="mt-3 text-[var(--text-secondary)]">
                    Sign in to your intelligent memory.
                </p>
            </div>

            <form
                onSubmit={handleSubmit(onSubmit)}
                className="space-y-5"
                noValidate
            >
                <Input
                    label="Email address"
                    type="email"
                    placeholder="you@example.com"
                    autoComplete="email"
                    icon={<Mail size={19} />}
                    error={errors.email?.message}
                    {...register('email')}
                />

                <Input
                    label="Password"
                    type="password"
                    placeholder="Enter your password"
                    autoComplete="current-password"
                    icon={<LockKeyhole size={19} />}
                    error={errors.password?.message}
                    {...register('password')}
                />

                {errors.root?.message && (
                    <div
                        role="alert"
                        className="rounded-xl border border-[var(--danger)] p-3 text-sm text-[var(--danger)]"
                    >
                        {errors.root.message}
                    </div>
                )}

                <Button
                    type="submit"
                    size="lg"
                    loading={isSubmitting}
                    className="w-full"
                >
                    {isSubmitting ? 'Signing in...' : 'Sign in'}

                    {!isSubmitting && <ArrowRight size={19} />}
                </Button>
            </form>

            <div className="my-8 h-px bg-[var(--border)]" />

            <p className="text-center text-sm text-[var(--text-secondary)]">
                New to MEMORA?{' '}

                <Link
                    to="/register"
                    className="font-extrabold text-[var(--primary)] hover:underline"
                >
                    Create an account
                </Link>
            </p>
        </AuthLayout>
    )
}
