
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
    Check,
    Circle,
    UserRound,
} from 'lucide-react'

import AuthLayout from '../components/auth/AuthLayout'
import Button from '../components/ui/Button'
import Input from '../components/ui/Input'

import { useAuth } from '../context/AuthContext'
import { getApiError } from '../services/api'

const registerSchema = z.object({
    full_name: z
        .string()
        .trim()
        .min(2, 'Please enter your full name.')
        .max(100, 'Name is too long.'),

    email: z
        .string()
        .trim()
        .email('Please enter a valid email address.'),

    password: z
        .string()
        .min(8, 'Use at least 8 characters.')
        .max(128, 'Password is too long.'),

    confirmPassword: z.string(),
}).refine(
    (data) => data.password === data.confirmPassword,
    {
        message: 'Passwords do not match.',
        path: ['confirmPassword'],
    }
)

type RegisterForm = z.infer<typeof registerSchema>

export default function RegisterPage() {
    const navigate = useNavigate()

    const { register: createAccount } = useAuth()

    const {
        register,
        handleSubmit,
        watch,
        setError,
        formState: {
            errors,
            isSubmitting,
        },
    } = useForm<RegisterForm>({
        resolver: zodResolver(registerSchema),
        mode: 'onTouched',
        defaultValues: {
            full_name: '',
            email: '',
            password: '',
            confirmPassword: '',
        },
    })

    const password = watch('password')

    const requirements = [
        {
            label: 'At least 8 characters',
            valid: password.length >= 8,
        },
        {
            label: 'Contains uppercase and lowercase letters',
            valid:
                /[A-Z]/.test(password) &&
                /[a-z]/.test(password),
        },
        {
            label: 'Contains a number',
            valid: /\d/.test(password),
        },
        {
            label: 'Contains a special character',
            valid: /[^A-Za-z0-9]/.test(password),
        },
    ]

    const strength = password.length < 8
        ? 1
        : requirements.filter(
            (item) => item.valid
        ).length

    const strengthLabels = [
        '',
        'Weak',
        'Fair',
        'Good',
        'Strong',
    ]

    const strengthColors = [
        'var(--border)',
        '#E87858',
        '#D9A441',
        '#83B66D',
        '#237A50',
    ]

    async function onSubmit(data: RegisterForm) {
        try {
            await createAccount({
                full_name: data.full_name
                    .trim()
                    .replace(/\s+/g, ' '),

                email: data.email,
                password: data.password,
            })

            toast.success('Welcome to MEMORA!', {
                description:
                    'Your intelligent memory journey starts now.',
            })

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
            <div className="mb-7">

                <div className="mb-5 inline-flex items-center gap-2 rounded-full bg-[#E9CBA7] px-4 py-2 text-xs font-extrabold text-[#202824]">
                    <Sparkles size={14} />

                    Your new beginning
                </div>

                <h2 className="text-4xl font-extrabold tracking-[-0.055em]">
                    Make it memorable.
                </h2>

                <p className="mt-3 text-[var(--text-secondary)]">
                    Create your personal MEMORA workspace.
                </p>
            </div>

            <form
                onSubmit={handleSubmit(onSubmit)}
                className="space-y-4"
                noValidate
            >
                {/* FULL NAME */}

                <Input
                    label="Full name"
                    type="text"
                    placeholder="Enter your full name"
                    autoComplete="name"
                    maxLength={100}
                    icon={<UserRound size={19} />}
                    error={errors.full_name?.message}
                    {...register('full_name')}
                />

                {/* EMAIL */}

                <Input
                    label="Email address"
                    type="email"
                    placeholder="you@example.com"
                    autoComplete="email"
                    icon={<Mail size={19} />}
                    error={errors.email?.message}
                    {...register('email')}
                />

                {/* PASSWORD */}

                <Input
                    label="Password"
                    type="password"
                    placeholder="Create a password"
                    autoComplete="new-password"
                    maxLength={128}
                    icon={<LockKeyhole size={19} />}
                    error={errors.password?.message}
                    {...register('password')}
                />

                {/* PASSWORD STRENGTH */}

                {password.length > 0 && (
                    <div className="space-y-3 rounded-2xl bg-[var(--surface-secondary)] p-4">

                        <div className="flex gap-1.5">
                            {[1, 2, 3, 4].map((level) => (
                                <div
                                    key={level}
                                    className="h-1.5 flex-1 rounded-full transition-colors"
                                    style={{
                                        background:
                                            level <= strength
                                                ? strengthColors[strength]
                                                : 'var(--border)',
                                    }}
                                />
                            ))}
                        </div>

                        <p
                            className="text-xs font-bold"
                            aria-live="polite"
                        >
                            Password strength: {
                                strengthLabels[strength] || 'Weak'
                            }
                        </p>

                        {requirements.map((item) => (
                            <div
                                key={item.label}
                                className="flex items-center gap-2 text-xs"
                                style={{
                                    color: item.valid
                                        ? 'var(--success)'
                                        : 'var(--text-muted)',
                                }}
                            >
                                {item.valid
                                    ? <Check size={14} />
                                    : <Circle size={12} />}

                                {item.label}
                            </div>
                        ))}
                    </div>
                )}

                {/* CONFIRM PASSWORD */}

                <Input
                    label="Confirm password"
                    type="password"
                    placeholder="Repeat your password"
                    autoComplete="new-password"
                    maxLength={128}
                    icon={<LockKeyhole size={19} />}
                    error={errors.confirmPassword?.message}
                    {...register('confirmPassword')}
                />

                {/* API ERRORS */}

                {errors.root?.message && (
                    <div
                        role="alert"
                        className="rounded-xl border border-[var(--danger)] p-3 text-sm text-[var(--danger)]"
                    >
                        {errors.root.message}
                    </div>
                )}

                {/* SUBMIT BUTTON */}

                <Button
                    type="submit"
                    size="lg"
                    loading={isSubmitting}
                    className="w-full"
                >
                    {isSubmitting
                        ? 'Creating your account...'
                        : 'Create my account'}

                    {!isSubmitting && <ArrowRight size={19} />}
                </Button>
            </form>

            <div className="my-7 h-px bg-[var(--border)]" />

            <p className="text-center text-sm text-[var(--text-secondary)]">
                Already have an account?{' '}

                <Link
                    to="/login"
                    className="font-extrabold text-[var(--primary)] hover:underline"
                >
                    Sign in
                </Link>
            </p>
        </AuthLayout>
    )
}
