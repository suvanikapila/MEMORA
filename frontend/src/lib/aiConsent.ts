type UserId = number | string | null | undefined


function getConsentKey(
    userId: number | string
): string {

    return `memora-ai-consent:${userId}`
}


export function getAIConsent(
    userId: UserId
): boolean {

    if (userId == null) {
        return false
    }

    try {

        return sessionStorage.getItem(
            getConsentKey(userId)
        ) === 'true'

    } catch {

        return false
    }
}


export function saveAIConsent(
    userId: UserId,
    allowed: boolean
): void {

    if (userId == null) {
        return
    }

    try {

        if (allowed) {

            sessionStorage.setItem(
                getConsentKey(userId),
                'true'
            )

        } else {

            sessionStorage.removeItem(
                getConsentKey(userId)
            )
        }

    } catch {

        // Consent remains available in React state
        // if browser storage is unavailable.

    }
}


export function clearAIConsent(
    userId: UserId
): void {

    saveAIConsent(userId, false)
}