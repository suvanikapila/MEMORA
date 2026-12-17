import {
    useEffect,
    useRef,
    useState,
} from 'react'

import { Outlet } from 'react-router-dom'

import Sidebar from './Sidebar'
import Topbar from './Topbar'

import ReminderNotifications from
    '../productivity/ReminderNotifications'


export default function AppLayout() {

    const [mobileOpen, setMobileOpen] =
        useState(false)

    const dialogRef =
        useRef<HTMLDialogElement>(null)


    useEffect(() => {

        const dialog = dialogRef.current

        if (!dialog) return

        if (mobileOpen && !dialog.open) {

            dialog.showModal()
        }

        if (!mobileOpen && dialog.open) {

            dialog.close()
        }

    }, [mobileOpen])


    useEffect(() => {

        if (!mobileOpen) return

        const previousOverflow =
            document.body.style.overflow

        document.body.style.overflow = 'hidden'

        const media = window.matchMedia(
            '(min-width: 1024px)'
        )

        function handleResize() {

            if (media.matches) {

                setMobileOpen(false)
            }
        }

        media.addEventListener(
            'change',
            handleResize
        )

        return () => {

            document.body.style.overflow =
                previousOverflow

            media.removeEventListener(
                'change',
                handleResize
            )
        }

    }, [mobileOpen])


    return (

        <div className="min-h-screen">

            {/* DESKTOP SIDEBAR */}

            <div className="fixed bottom-4 left-4
                top-4 z-40 hidden w-[252px] lg:block">

                <Sidebar />

            </div>


            {/* MOBILE SIDEBAR */}

            <dialog
                ref={dialogRef}
                aria-label="Navigation menu"
                onClose={() => setMobileOpen(false)}
                onClick={event => {

                    if (
                        event.target === event.currentTarget
                    ) {

                        setMobileOpen(false)
                    }
                }}
                className="fixed inset-y-0 left-0
                    m-0 h-full max-h-none
                    w-[290px] max-w-[85vw]
                    border-0 bg-transparent p-3
                    backdrop:bg-black/50"
            >

                <Sidebar
                    onClose={() => setMobileOpen(false)}
                />

            </dialog>


            {/* MAIN APPLICATION */}

            <div className="min-w-0 lg:ml-[284px]">

                <Topbar
                    onMenuClick={() => setMobileOpen(true)}
                />

                <main
                    id="main-content"
                    className="mx-auto max-w-[1600px]
                        px-4 py-6 md:px-8 md:py-8"
                >

                    <Outlet />

                </main>

            </div>


            {/* GLOBAL REMINDER NOTIFICATIONS */}

            <ReminderNotifications />

        </div>
    )
}