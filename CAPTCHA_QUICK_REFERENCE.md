# 🚀 CAPTCHA Quick Reference Card

## For Developers

### Files Modified
- `sams/settings.py` - Configuration
- `accounts/forms.py` - Added CAPTCHA fields
- `templates/accounts/login.html` - Added widget
- `templates/accounts/add_student.html` - Added widget
- `templates/accounts/forgot_password.html` - Added widget

### Key Settings (sams/settings.py)
```python
INSTALLED_APPS = [
    # ...
    'captcha',  # ← Added
    # ...
]

RECAPTCHA_PUBLIC_KEY = '6LeIxAcTAAAAAJcZVRqyHh71UMIEGNQ_MXjiZKhI'  # Test key
RECAPTCHA_PRIVATE_KEY = '6LeIxAcTAAAAAGG-vFI1TnRWxMZNFuojJ4WifJWe'  # Test key
SILENCED_SYSTEM_CHECKS = ['captcha.recaptcha_test_key_error']  # For dev only
```

### Form Pattern
```python
from captcha.fields import ReCaptchaField
from captcha.widgets import ReCaptchaV2Checkbox

class YourForm(forms.Form):
    # ... existing fields ...
    captcha = ReCaptchaField(widget=ReCaptchaV2Checkbox())
```

### Template Pattern
```html
<form method="post">
    {% csrf_token %}
    <!-- existing fields -->
    
    <div class="form-group">
        {{ form.captcha }}
    </div>
    
    <button type="submit">Submit</button>
</form>
```

## For Production Deployment

### Step 1: Get Real Keys
Visit: https://www.google.com/recaptcha/admin/create
- Choose: reCAPTCHA v2 → "I'm not a robot" Checkbox
- Add your domain
- Get Site Key and Secret Key

### Step 2: Update Settings
```python
RECAPTCHA_PUBLIC_KEY = 'your-real-site-key-here'
RECAPTCHA_PRIVATE_KEY = 'your-real-secret-key-here'
# Remove this line:
# SILENCED_SYSTEM_CHECKS = ['captcha.recaptcha_test_key_error']
```

### Step 3: Deploy & Test
- Deploy your application
- Test all protected forms
- Verify CAPTCHA appears and works

## Testing

### Local Testing
```bash
python manage.py runserver
# Test URLs:
# http://127.0.0.1:8000/accounts/login/
# http://127.0.0.1:8000/accounts/add-student/
# http://127.0.0.1:8000/accounts/forgot-password/
```

### What to Look For
- ✅ CAPTCHA checkbox visible
- ✅ Shows "reCAPTCHA playground" (test keys)
- ✅ Form submits after checking
- ✅ No console errors

## Troubleshooting

| Issue | Solution |
|-------|----------|
| CAPTCHA not showing | Check `captcha` in INSTALLED_APPS |
| "Invalid reCAPTCHA" | Verify keys are correct |
| Template error | Add `{{ form.captcha }}` to template |
| Import error | Run `pip install django-recaptcha` |

## Quick Commands

```bash
# Install package
pip install django-recaptcha

# Check installation
python -c "import captcha; print(captcha.__version__)"

# Run server
python manage.py runserver

# Create migrations (if needed)
python manage.py makemigrations
python manage.py migrate
```

## Protected Forms

| Form | Location | Status |
|------|----------|--------|
| Login | accounts/forms.py → LoginForm | ✅ |
| Student Registration | accounts/forms.py → StudentRegistrationForm | ✅ |
| Teacher Registration | accounts/forms.py → TeacherRegistrationForm | ✅ |
| Forgot Password | accounts/forms.py → ForgotPasswordForm | ✅ |

## Environment Variables (Recommended for Production)

```python
import os

RECAPTCHA_PUBLIC_KEY = os.environ.get('RECAPTCHA_PUBLIC_KEY', 'test-key')
RECAPTCHA_PRIVATE_KEY = os.environ.get('RECAPTCHA_PRIVATE_KEY', 'test-key')
```

Then set in your environment:
```bash
export RECAPTCHA_PUBLIC_KEY="your-key"
export RECAPTCHA_PRIVATE_KEY="your-secret"
```

## Documentation Files

- **CAPTCHA_SETUP.md** - Complete guide
- **CAPTCHA_VISUAL_GUIDE.md** - Visual examples
- **CAPTCHA_IMPLEMENTATION_SUMMARY.md** - What was done
- **README.md** - Updated with CAPTCHA info

## One-Liner Summary

> "We added Google reCAPTCHA v2 to login, registration, and password reset forms to prevent bot attacks, using test keys for development and requiring real keys for production."

## Current Status

✅ **Implementation Complete**  
✅ **Development Ready**  
⚠️ **Production: Need Real Keys**

---

**Keep this card handy for quick reference!**
