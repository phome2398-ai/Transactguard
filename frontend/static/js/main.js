// Common JavaScript for Transaction Problem Detection and Alert System

document.addEventListener('DOMContentLoaded', function () {
    // Check notifications unread count for user session
    const notifBadge = document.getElementById('nav-notif-badge');
    if (notifBadge) {
        fetch('/notifications', { headers: { 'Accept': 'application/json' } })
            .then(res => res.json())
            .then(data => {
                if (data && data.unread_count !== undefined) {
                    if (data.unread_count > 0) {
                        notifBadge.textContent = data.unread_count;
                        notifBadge.style.display = 'inline-block';
                    } else {
                        notifBadge.style.display = 'none';
                    }
                }
            })
            .catch(() => {});
    }

    // Auto-dismiss flash alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.transition = 'opacity 0.5s ease';
            alert.style.opacity = '0';
            setTimeout(() => alert.remove(), 500);
        }, 5000);
    });
});

// Quick-fill helper for demo login / forms
function fillLoginForm(email, password) {
    const emailField = document.getElementById('email');
    const passField = document.getElementById('password');
    if (emailField && passField) {
        emailField.value = email;
        passField.value = password;
    }
}

// Quick-fill helper for transaction simulator
function setTransactionScenario(amount, institution, outcome, isDiscrepancy = false) {
    const amtField = document.getElementById('amount');
    const instField = document.getElementById('institution');
    const outcomeField = document.getElementById('simulated_outcome');
    const discCheckbox = document.getElementById('is_incorrect_beneficiary');
    const notesGroup = document.getElementById('notes-group');

    if (amtField) amtField.value = amount;
    if (instField) instField.value = institution;
    if (outcomeField) outcomeField.value = outcome;
    if (discCheckbox) {
        discCheckbox.checked = isDiscrepancy;
        if (notesGroup) {
            notesGroup.style.display = isDiscrepancy ? 'block' : 'none';
        }
    }
}
