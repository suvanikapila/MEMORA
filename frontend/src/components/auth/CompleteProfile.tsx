
import { useState } from 'react'
import type { FormEvent } from 'react'

import {
    UserRound,
    ArrowRight,
    Sparkles,
} from 'lucide-react'

import { toast } from 'sonner'

import { useAuth } from '../../context/AuthContext'
import { getApiError } from '../../services/api'

import Input from '../ui/Input'
import Button from '../ui/Button'

export default function CompleteProfile() {
    const { updateProfile } = useAuth()

    const [name, setName] = useState('')
    const [error, setError] = useState('')
    const [loading, setLoading] = useState(false)

    async function handleSubmit(
        event: FormEvent<HTMLFormElement>
    ) {
        event.preventDefault()

        if (loading) return

        const normalizedName = name
            .trim()
            .replace(/\s+/g, ' ')

        if (normalizedName.length < 2) {
            setError('Please enter your full name.')
            return
        }

        if (normalizedName.length > 100) {
            setError('Name is too long.')
            return
        }

        setLoading(true)
        setError('')

        try {
            await updateProfile(normalizedName)

            toast.success('Your profile is ready!', {
                description:
                    'MEMORA now knows what to call you.',
            })
        } catch (error) {
            setError(getApiError(error))
        } finally {
            setLoading(false)
        }
    }

    return (
        <section className="memora-card animate-enter mt-6 p-6 md:p-8">

            <div className="mb-5 flex h-12 w-12 items-center justify-center rounded-2xl bg-[#D5E88B] text-[#164A41]">
                <Sparkles size={24} />
            </div>

            <h2 className="text-2xl">
                Let's make it personal.
            </h2>

            <p className="mt-2 text-sm text-[var(--text-secondary)]">
                What should MEMORA call you?
                Complete your profile for a more personal experience.
            </p>

            <form
                onSubmit={handleSubmit}
                className="mt-6 max-w-lg space-y-4"
                noValidate
            >
                <Input
                    label="Your full name"
                    placeholder="Enter your full name"
                    autoComplete="name"
                    maxLength={100}
                    value={name}
                    onChange={(event) => {
                        setName(event.target.value)
                        setError('')
                    }}
                    icon={<UserRound size={19} />}
                    error={error}
                    disabled={loading}
                />

                <Button
                    type="submit"
                    loading={loading}
                    size="lg"
                >
                    {loading
                        ? 'Saving your profile...'
                        : 'Save my profile'}

                    {!loading && <ArrowRight size={18} />}
                </Button>
            </form>
        </section>
    )
}
