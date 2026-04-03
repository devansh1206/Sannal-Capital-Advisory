# Registration Flow Implementation

## Overview
Implemented a dual registration flow that allows users to register either as **Customers** or **Channel Partners**, with different approval workflows for each.

## Key Features

### 1. Registration Form Updates
- Added radio button selection for user type (Customer vs Channel Partner)
- Dynamic form fields that show/hide based on selected user type
- Channel partner-specific fields: Company Name, PAN Number
- JavaScript validation for required fields

### 2. Registration Logic

#### Customer Registration:
- User type: `CUSTOMER`
- Account Status: **Active immediately**
- Can log in and access services right after registration
- Success message directs to login page

#### Channel Partner Registration:
- User type: `CHANNEL_PARTNER`
- Account Status: **Inactive (pending approval)**
- Auto-creates `ChannelPartnerProfile` with `approval_status='PENDING'`
- Redirects to special "Registration Pending" page
- Cannot log in until approved by management
- Management receives email notification

### 3. Login Flow Enhancements
- Checks if channel partner account is pending approval
- Shows appropriate message for pending/rejected accounts:
  - **PENDING**: "Your account is pending approval. You will be notified once approved."
  - **REJECTED**: Shows rejection reason
- Prevents inactive users from logging in

### 4. New Pages Created

#### Registration Pending Page (`registration_pending.html`)
- Shown to channel partners after registration
- Explains approval process and timeline
- Sets clear expectations about email notifications
- Provides links back to home and login pages

### 5. Automated Workflows

#### Signal Handlers:
1. **On User Creation** (CustomUser):
   - CHANNEL_PARTNER: Creates profile, sets inactive, sends notification
   - CUSTOMER: Ensures account is active

2. **On Profile Creation** (ChannelPartnerProfile):
   - Sets user.is_active = False for pending approvals
   - Sends email to management

3. **On Approval Status Change**:
   - Sends email notification to channel partner
   - Updates user.is_active status

## File Changes

### Modified Files:
1. `core/views.py` - Updated register(), user_login(), added registration_pending()
2. `core/templates/core/register.html` - Added user type selection and dynamic fields
3. `core/signals.py` - Enhanced to handle customer vs channel partner creation
4. `core/urls.py` - Added registration_pending route

### New Files:
1. `core/templates/core/registration_pending.html` - Approval waiting page
2. `core/approval_utils.py` - Notification utilities (already exists)
3. `core/management/commands/list_pending_approvals.py` - Admin command (already exists)

## Admin Actions

Management can now:
1. View all pending channel partner registrations in Django Admin
2. Approve/reject individually or in bulk
3. Track who approved and when
4. Add rejection reasons

## User Experience Flow

### Customer Journey:
```
Register → Fill Form → Select "Customer" → Submit → 
Login Page (success message) → Login → Access Services
```

### Channel Partner Journey:
```
Register → Fill Form → Select "Channel Partner" → 
Fill Company Details → Submit → 
"Registration Pending" Page → 
Wait for Email → 
[After Approval] Login → Access Dashboard
```

## Testing Checklist
- [ ] Register as customer - should be active immediately
- [ ] Register as channel partner - should see pending page
- [ ] Try to login as pending channel partner - should see warning
- [ ] Admin approves channel partner - user should receive email
- [ ] Approved channel partner can now login
- [ ] Rejected channel partner sees rejection message

## Next Steps (Optional Enhancements)
1. Add SMS notifications for approval status
2. Create customer profile auto-creation
3. Add dashboard redirect based on user type
4. Implement role-based menu/navigation
5. Add channel partner onboarding wizard after approval
