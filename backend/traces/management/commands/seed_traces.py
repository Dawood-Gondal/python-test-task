import random

from django.core.management.base import BaseCommand

from traces.models import Trace


SEED_TRACES = [
    # Billing
    (
        "Can you explain why my invoice for March is higher than usual?",
        "I can help with that. Your March invoice includes prorated charges for your plan upgrade on March 5th and additional usage. You can see the breakdown in the billing section under Invoices.",
        "Billing",
    ),
    (
        "How do I update the credit card on my account?",
        "You can update your payment method by going to Settings → Billing → Payment Methods and adding your new card. Once saved, it will be used for future charges.",
        "Billing",
    ),
    (
        "What are the differences in pricing between the Pro and Business plans?",
        "The Pro plan includes up to 5 team members and 100K events per month. The Business plan includes SSO, higher limits, and priority support. You can see a full comparison on the Pricing page.",
        "Billing",
    ),
    # Refund
    (
        "I was charged twice this month, can I get a refund for one of the charges?",
        "I’m sorry for the confusion. Yes, we can help with that. I’ve flagged the duplicate charge and our billing team will issue a refund to your original payment method within 5–7 business days.",
        "Refund",
    ),
    (
        "I canceled yesterday but still got billed today. I want my money back.",
        "I understand your frustration. Since you canceled right before the billing date, the charge still went through. I’ve submitted a request to refund this payment in full.",
        "Refund",
    ),
    (
        "The trial auto-renewed and I didn’t mean to continue. Can I get a refund?",
        "Our policy allows a refund within 7 days of renewal for accidental charges. I’ve initiated a review and, if approved, the full amount will be refunded to your card.",
        "Refund",
    ),
    # Account Access
    (
        "I can’t log in because it says my account is locked.",
        "It looks like your account was locked after multiple failed login attempts. I’ve sent you an email with a secure link to unlock your account and reset your password.",
        "Account Access",
    ),
    (
        "I lost access to my authenticator app and can’t get past 2FA.",
        "Since you no longer have access to your authenticator app, you can use one of your backup codes or request a 2FA reset via the security page. I’ve emailed you a link to start that process.",
        "Account Access",
    ),
    (
        "I forgot my password and the reset email isn’t arriving.",
        "Please check your spam folder and confirm that the email on your profile is correct. I’ve just triggered another password reset email; if you still don’t receive it, let me know.",
        "Account Access",
    ),
    # Cancellation
    (
        "I want to cancel my subscription at the end of this billing period.",
        "You can schedule a cancellation by going to Settings → Billing → Subscription and selecting “Cancel at period end.” Your access will continue until the current term expires.",
        "Cancellation",
    ),
    (
        "Please downgrade my plan from Business to Pro.",
        "You can downgrade your plan under Settings → Billing → Subscription. When you switch to Pro, the new pricing will apply from your next billing cycle.",
        "Cancellation",
    ),
    (
        "Close my account and delete all my data.",
        "I’m sorry to see you go. You can close your account from Settings → Account → Close Account. Once confirmed, your data will be queued for deletion according to our data retention policy.",
        "Cancellation",
    ),
    # General Inquiry
    (
        "Does your platform support exporting reports to CSV?",
        "Yes, you can export any report to CSV from the Reports page by clicking the Export button in the top-right corner.",
        "General Inquiry",
    ),
    (
        "How do I invite new team members to my workspace?",
        "You can invite teammates by going to Settings → Team and clicking “Invite member.” Enter their email address and assign a role to send the invite.",
        "General Inquiry",
    ),
    (
        "Can I integrate your service with Slack for notifications?",
        "Absolutely. You can connect Slack from the Integrations page and choose which events should trigger notifications in your channels.",
        "General Inquiry",
    ),
]


class Command(BaseCommand):
    help = "Seed the database with example traces for all categories."

    def handle(self, *args, **options):
        if Trace.objects.exists():
            self.stdout.write(self.style.WARNING("Traces already exist; skipping seed."))
            return

        created = 0
        # Repeat and slightly randomize response_time_ms to reach at least 20 traces.
        while created < 20:
            for user_message, bot_response, category in SEED_TRACES:
                response_time_ms = random.randint(400, 1600)
                Trace.objects.create(
                    user_message=user_message,
                    bot_response=bot_response,
                    category=category,
                    response_time_ms=response_time_ms,
                )
                created += 1
                if created >= 20:
                    break

        self.stdout.write(self.style.SUCCESS(f"Seeded {created} traces."))

