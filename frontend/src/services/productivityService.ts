import api from './api'

import type {
    GoogleTask,
    GoogleTaskCreate,
    GoogleTaskUpdate,
    GoogleTasksResponse,
    GoogleActionResponse,
} from '../types/productivity'


const BASE_URL = '/integrations/google'


export class ProductivityOperationError extends Error {

    constructor(message: string) {

        super(message)

        this.name = 'ProductivityOperationError'
    }
}


function validateAction(
    result: GoogleActionResponse,
): GoogleActionResponse {

    if (result.status !== 'success') {

        throw new ProductivityOperationError(
            result.message || 'The operation failed.'
        )
    }

    return result
}


function taskUrl(task: GoogleTask): string {

    return (
        `${BASE_URL}/tasks/` +
        encodeURIComponent(task.external_id)
    )
}


export const productivityService = {

    async getTasks(
        signal?: AbortSignal,
    ): Promise<GoogleTasksResponse> {

        const response =
            await api.get<GoogleTasksResponse>(

                `${BASE_URL}/tasks`,

                {
                    params: {

                        limit: 100,

                        include_completed: true,
                    },

                    signal,
                }
            )

        return response.data
    },


    async createTask(
        data: GoogleTaskCreate,
    ): Promise<GoogleActionResponse> {

        const response =
            await api.post<GoogleActionResponse>(

                `${BASE_URL}/tasks`,

                data
            )

        return validateAction(response.data)
    },


    async updateTask(
        task: GoogleTask,
        data: GoogleTaskUpdate,
    ): Promise<GoogleActionResponse> {

        const response =
            await api.patch<GoogleActionResponse>(

                taskUrl(task),

                data,

                {
                    params: {
                        task_list_id:
                            task.task_list_id,
                    },
                }
            )

        return validateAction(response.data)
    },


    async completeTask(
        task: GoogleTask,
    ): Promise<GoogleActionResponse> {

        const response =
            await api.post<GoogleActionResponse>(

                `${taskUrl(task)}/complete`,

                undefined,

                {
                    params: {
                        task_list_id:
                            task.task_list_id,
                    },
                }
            )

        return validateAction(response.data)
    },


    async reopenTask(
        task: GoogleTask,
    ): Promise<GoogleActionResponse> {

        return this.updateTask(task, {

            status: 'needsAction',
        })
    },


    async deleteTask(
        task: GoogleTask,
    ): Promise<GoogleActionResponse> {

        const response =
            await api.delete<GoogleActionResponse>(

                taskUrl(task),

                {
                    params: {
                        task_list_id:
                            task.task_list_id,
                    },
                }
            )

        return validateAction(response.data)
    },
}