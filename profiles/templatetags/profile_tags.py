from django import template

register = template.Library()

# Get initials from profile names:
@register.filter
def initials(profile):
    if not profile:
        return ''

    first_name = getattr(profile, 'first_name', '') or ''
    last_name = getattr(profile, 'last_name', '') or ''
    return (
        f'{first_name[:1]}{last_name[:1]}'.upper()
        or '?'
    )

# Display a profile's role
@register.simple_tag
def profile_role(profile):
    if profile.__class__.__name__=='CoachProfile':
        return 'Coach'
    if profile.__class__.__name__=='AthleteProfile':
        return 'Athlete'

    return ''
