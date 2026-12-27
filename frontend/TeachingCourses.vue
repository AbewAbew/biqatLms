<template>
	<div class="grid grid-cols-1 gap-8 md:grid-cols-2 lg:grid-cols-3 2xl:grid-cols-4">
		<article v-for="course in courses" :key="course.name" class="flex min-w-0 flex-col">
			<component
				:is="course.editor || course.published ? RouterLink : 'div'"
				:to="course.editor || course.published ? destination(course) : undefined"
				class="flex-1"
			>
				<CourseCard :course="course" />
			</component>
			<div class="mt-3 flex flex-wrap items-center gap-2 text-sm text-ink-gray-6">
				<Badge :theme="course.published ? 'green' : course.biqat_changes_requested ? 'orange' : 'gray'">
					{{ course.published ? __('Published') : course.biqat_changes_requested ? __('Changes requested') : course.status || __('Draft') }}
				</Badge>
				<span v-if="course.groups?.length" class="break-words">{{ course.groups.join(', ') }}</span>
			</div>
			<div class="mt-2 flex flex-wrap gap-2">
				<Button
					v-if="course.pending != null"
					@click="router.push({ name: 'Grading', query: { course: course.name } })"
				>
					{{ __('Grading') }} ({{ course.pending }})
				</Button>
				<Button
					v-if="course.editor || course.published"
					variant="outline"
					@click="router.push(destination(course))"
				>
					{{ course.editor ? __('Manage course') : __('Open course') }}
				</Button>
				<Button
					v-if="course.editor && !course.published && course.status !== 'Under Review'"
					variant="solid"
					:loading="submitting === course.name"
					:disabled="!!submitting"
					@click="submit(course)"
				>
					{{ __('Submit for review') }}
				</Button>
			</div>
		</article>
	</div>
</template>

<script setup>
import { ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { Badge, Button, toast } from 'frappe-ui'
import CourseCard from '@/components/CourseCard.vue'

const props = defineProps({ courses: Array, review: Function })
const router = useRouter()
const destination = (course) => ({ name: 'CourseDetail', params: { courseName: course.name } })
const submitting = ref('')
async function submit(course) {
	submitting.value = course.name
	try {
		await props.review(course)
	} catch (error) {
		toast.error(error.message || __('Unable to submit course'))
	} finally {
		submitting.value = ''
	}
}
</script>
