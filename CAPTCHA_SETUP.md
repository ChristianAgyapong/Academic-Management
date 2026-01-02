# Google reCAPTCHA Implementation Guide

## Overview
This document provides comprehensive instructions for setting up and configuring Google reCAPTCHA in the Student Academic Management System (SAMS). CAPTCHA has been integrated to prevent bot attacks on critical forms without changing the core functionality of the application.

## What Has Been Implemented

### 🔒 CAPTCHA Protection Added To:
1. **Login Form** - Prevents brute force attacks
2. **Student Registration Form** - Prevents bot registrations
3. **Teacher Registration Form** - Prevents bot registrations  
4. **Forgot Password Form** - Prevents abuse of password reset

## Prerequisites
✅ `django-recaptcha` package (already installed)

## Step 1: Get Your reCAPTCHA Keys

### For Development (Test Keys - Already Configured)
The application is currently configured with Google's test keys that always pass validation:
- **Site Key**: `6LeIxAcTAAAAAJcZVRqyHh71UMIEGNQ_MXjiZKhI`
- **Secret Key**: `6LeIxAcTAAAAAGG-vFI1TnRWxMZNFuojJ4WifJWe`

**Note:** These test keys work locally but should NEVER be used in production!

### For Production (Get Real Keys)
1. Go to https://www.google.com/recaptcha/admin/create
2. Sign in with your Google account
3. Register your site:
   - **Label**: Your site name (e.g., "SAMS Production")
   - **reCAPTCHA type**: Choose "reCAPTCHA v2" → "I'm not a robot" Checkbox
   - **Domains**: Add domains **one per line** (press Enter after each):
     - For local testing: Add `localhost` (press Enter) then `127.0.0.1`
     - For production: Add your actual domain (e.g., `yourdomain.com`)
     - **Important**: Enter each domain separately, NO spaces, commas, or protocols
   - Accept the terms and click "Submit"
4. Copy your **Site Key** and **Secret Key**

**Domain Format Rules**:
- ✅ Correct: `localhost`, `127.0.0.1`, `yourdomain.com`
- ❌ Wrong: `http://localhost`, `localhost:8000`, `localhost 127.0.0.1`

## Step 2: Configure Your Keys

### Update `sams/settings.py`

Replace the test keys with your production keys:

```python
# Google reCAPTCHA Configuration
RECAPTCHA_PUBLIC_KEY = 'your-site-key-here'  # Replace with your actual Site Key
RECAPTCHA_PRIVATE_KEY = 'your-secret-key-here'  # Replace with your actual Secret Key
```

**For development/testing only:**
```python
# Remove this line in production
SILENCED_SYSTEM_CHECKS = ['captcha.recaptcha_test_key_error']
```

## Step 3: Configuration Options (Optional)

### Additional Settings You Can Add

```python
# Use reCAPTCHA v2 Invisible (optional alternative)
# RECAPTCHA_WIDGET = 'captcha.widgets.ReCaptchaV2Invisible'

# Use reCAPTCHA v3 (scores users instead of checkbox)
# RECAPTCHA_VERSION = 'v3'
# RECAPTCHA_PUBLIC_KEY = 'your-v3-site-key'
# RECAPTCHA_PRIVATE_KEY = 'your-v3-secret-key'
# RECAPTCHA_REQUIRED_SCORE = 0.85

# For local development without internet
# RECAPTCHA_DOMAIN = 'www.recaptcha.net'  # Use this if google.com is blocked
```

## Files Modified

### Backend (Forms)
- ✅ `accounts/forms.py` - Added CAPTCHA field to:
  - `LoginForm`
  - `StudentRegistrationForm`
  - `TeacherRegistrationForm`
  - `ForgotPasswordForm`

### Settings
- ✅ `sams/settings.py` - Added:
  - `captcha` to `INSTALLED_APPS`
  - reCAPTCHA configuration keys
  - Silenced test key warning for development

### Templates
- ✅ `templates/accounts/login.html` - Added CAPTCHA widget
- ✅ `templates/accounts/add_student.html` - Added CAPTCHA widget
- ✅ `templates/accounts/forgot_password.html` - Added CAPTCHA widget

**Note:** If you have an `add_teacher.html` template, you'll need to add the CAPTCHA widget manually. See the example below.

## How to Add CAPTCHA to Additional Forms

If you need to add CAPTCHA to other forms in the future:

### 1. Update the Form Class
```python
from captcha.fields import ReCaptchaField
from captcha.widgets import ReCaptchaV2Checkbox

class YourForm(forms.Form):
    # ... existing fields ...
    captcha = ReCaptchaField(widget=ReCaptchaV2Checkbox())
```

### 2. Update the Template
```html
<form method="post">
    {% csrf_token %}
    
    <!-- Your existing form fields -->
    
    <!-- Add CAPTCHA widget -->
    <div class="form-group">
        {{ form.captcha }}
        {% if form.captcha.errors %}
            <div class="text-danger">{{ form.captcha.errors.0 }}</div>
        {% endif %}
    </div>
    
    <button type="submit">Submit</button>
</form>
```

## Testing

### Development Testing
1. Start your Django development server:
   ```bash
   python manage.py runserver
   ```

2. Test the following pages:
   - Login page: http://127.0.0.1:8000/accounts/login/
   - Student registration: http://127.0.0.1:8000/accounts/add-student/
   - Password reset: http://127.0.0.1:8000/accounts/forgot-password/

3. With test keys, the CAPTCHA will always pass (you'll see "reCAPTCHA playground" watermark)

### Production Testing
1. Deploy your application with production keys
2. Test that CAPTCHA appears and functions correctly
3. Verify that form submission fails without completing CAPTCHA
4. Check that valid CAPTCHA allows form submission

## Troubleshooting

### CAPTCHA Not Showing
- **Issue**: CAPTCHA widget not visible on the page
- **Solution**: 
  - Ensure `captcha` is in `INSTALLED_APPS`
  - Check that you're using `{{ form.captcha }}` in template
  - Verify internet connection (reCAPTCHA requires external resources)

### "Invalid reCAPTCHA" Error
- **Issue**: Form submission fails with CAPTCHA error
- **Solution**:
  - Double-check your Site Key and Secret Key
  - Ensure keys match your reCAPTCHA version (v2 vs v3)
  - Verify domain is registered in reCAPTCHA admin console
  - Check server can reach Google's reCAPTCHA servers

### Test Key Warning
- **Issue**: Django shows warning about test keys
- **Solution**: 
  - For development: Add `SILENCED_SYSTEM_CHECKS = ['captcha.recaptcha_test_key_error']`
  - For production: Use real keys

### Localhost Testing Issues
- **Issue**: CAPTCHA not working on localhost
- **Solution**: 
  - Use test keys for localhost (already configured)
  - Or register `localhost` and `127.0.0.1` as domains in reCAPTCHA admin

## Security Best Practices

1. **Never commit production keys** to version control
   - Use environment variables for production keys
   - Add `.env` file to `.gitignore`

2. **Use environment variables** in production:
   ```python
   import os
   RECAPTCHA_PUBLIC_KEY = os.environ.get('RECAPTCHA_PUBLIC_KEY')
   RECAPTCHA_PRIVATE_KEY = os.environ.get('RECAPTCHA_PRIVATE_KEY')
   ```

3. **Implement rate limiting** as an additional security layer
4. **Monitor failed CAPTCHA attempts** in your logs
5. **Regularly rotate your keys** if compromised

## Benefits of This Implementation

✅ **Bot Protection** - Prevents automated submissions
✅ **Brute Force Prevention** - Adds friction to password guessing
✅ **Spam Reduction** - Reduces fake registrations
✅ **User-Friendly** - Single checkbox interaction
✅ **No Core Changes** - Original app functionality preserved
✅ **Easy to Disable** - Simply remove CAPTCHA field from forms if needed

## Alternative: Disable CAPTCHA (If Needed)

If you need to temporarily disable CAPTCHA:

1. Comment out CAPTCHA imports in `accounts/forms.py`:
   ```python
   # from captcha.fields import ReCaptchaField
   # from captcha.widgets import ReCaptchaV2Checkbox
   ```

2. Comment out CAPTCHA fields in all forms:
   ```python
   # captcha = ReCaptchaField(widget=ReCaptchaV2Checkbox())
   ```

3. Remove CAPTCHA widgets from templates

## Additional Resources

- [django-recaptcha Documentation](https://github.com/torchbox/django-recaptcha)
- [Google reCAPTCHA Developer Guide](https://developers.google.com/recaptcha/intro)
- [reCAPTCHA Admin Console](https://www.google.com/recaptcha/admin)

## Support

If you encounter issues not covered in this guide:
1. Check Django error logs for detailed error messages
2. Verify all configuration steps were followed correctly
3. Test with Google's test keys first before using production keys
4. Review the django-recaptcha GitHub issues page

---

**Last Updated**: January 2, 2026
**Version**: 1.0
**Tested with**: Django 4.2.7, django-recaptcha 4.0.0
