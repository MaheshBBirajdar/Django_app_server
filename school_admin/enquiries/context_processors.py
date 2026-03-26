from .models import Enquiry

def enquiry_count(request):
    count = Enquiry.objects.filter(status='NEW').count()
    return {'new_enquiry_count': count}