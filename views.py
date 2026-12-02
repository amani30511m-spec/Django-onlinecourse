from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Course, Enrollment, Question, Choice, Submission


def extract_answers(request):
    submitted_answers = []
    for key in request.POST:
        if key.startswith('choice'):
            value = request.POST[key]
            choice_id = int(value)
            submitted_answers.append(choice_id)
    return submitted_answers


@login_required
def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    user = request.user
    enrollment, _ = Enrollment.objects.get_or_create(user=user, course=course)

    submission = Submission.objects.create(enrollment=enrollment)
    choice_ids = extract_answers(request)
    if choice_ids:
        choices = Choice.objects.filter(id__in=choice_ids)
        submission.choices.set(choices)
    submission.save()

    return redirect('onlinecourse:show_exam_result', course_id=course.id, submission_id=submission.id)


@login_required
def show_exam_result(request, course_id, submission_id):
    context = {}
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(Submission, pk=submission_id)

    selected_ids = list(submission.choices.values_list('id', flat=True))
    total_score = 0
    max_score = 0

    questions = Question.objects.filter(course=course)
    for question in questions:
        max_score += question.grade
        if question.is_get_score(selected_ids):
            total_score += question.grade

    grade_percentage = int((total_score / max_score) * 100) if max_score > 0 else 0

    context['course'] = course
    context['grade'] = grade_percentage
    context['score'] = total_score
    context['max_score'] = max_score
    context['choices'] = selected_ids
    context['submission'] = submission

    return render(request, 'onlinecourse/exam_result_bootstrap.html', context)
