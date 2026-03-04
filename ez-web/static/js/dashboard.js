let currentLeadId = null;
let currentLeadName = null;
let currentLeadPhone = null;
let confirmDialogCallback = null;
 // Custom Toast Notification System
function showToast(message, type = 'info', duration = 4000) {
    const container = document.getElementById('toast-container');
    if (!container) return;
     const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    
    const icons = {
success: 'fa-check-circle',
error: 'fa-exclamation-circle',
warning: 'fa-exclamation-triangle',
info: 'fa-info-circle'
    };
     toast.innerHTML = `
<div class="toast-icon">
    <i class="fas ${icons[type] || icons.info}"></i>
</div>
<div class="toast-content">
    <div class="toast-message">${message}</div>
</div>
<button class="toast-close" onclick="this.parentElement.remove()">&times;</button>
    `;
     container.appendChild(toast);
     // Auto remove after duration
    setTimeout(() => {
toast.classList.add('hiding');
setTimeout(() => toast.remove(), 300);
    }, duration);
}
 // Custom Confirm Dialog
function showConfirmDialog(message, title = 'Confirm Action', confirmText = 'Confirm', onConfirm) {
    document.getElementById('confirm-dialog-title').textContent = title;
    document.getElementById('confirm-dialog-message').textContent = message;
    document.getElementById('confirm-dialog-confirm-btn').textContent = confirmText;
    confirmDialogCallback = onConfirm;
    document.getElementById('confirm-dialog-overlay').classList.add('active');
}
 function confirmDialogConfirm() {
    if (confirmDialogCallback) {
confirmDialogCallback();
    }
    document.getElementById('confirm-dialog-overlay').classList.remove('active');
    confirmDialogCallback = null;
}
 function confirmDialogCancel() {
    document.getElementById('confirm-dialog-overlay').classList.remove('active');
    confirmDialogCallback = null;
}
 // Close confirm dialog on overlay click
document.getElementById('confirm-dialog-overlay').addEventListener('click', function(e) {
    if (e.target === this) {
confirmDialogCancel();
    }
});
function switchTab(tab) {
    try {
        // Remove active class from all tabs
        document.querySelectorAll('.tab').forEach(t => {
            try {
                t.classList.remove('active');
            } catch (err) {
                console.error('Error removing active class from tab:', err);
            }
        });
        
        // Remove active class from all tab contents
        document.querySelectorAll('.tab-content').forEach(c => {
            try {
                c.classList.remove('active');
            } catch (err) {
                console.error('Error removing active class from tab-content:', err);
            }
        });
        
        // Activate the selected tab
        const tabs = document.querySelectorAll('.tab');
        
        if (tab === 'leads') {
            const tabs = document.querySelectorAll('.tab');
            const leadsTab = document.getElementById('leads-tab');
            if (tabs[0]) tabs[0].classList.add('active');
            if (leadsTab) leadsTab.classList.add('active');
        } else if (tab === 'messages') {
            const tabs = document.querySelectorAll('.tab');
            const messagesTab = document.getElementById('messages-tab');
            if (tabs[1]) tabs[1].classList.add('active');
            if (messagesTab) messagesTab.classList.add('active');
        } else if (tab === 'team') {
            const tabs = document.querySelectorAll('.tab');
            const teamTab = document.getElementById('team-tab');
            if (tabs[2]) tabs[2].classList.add('active');
            if (teamTab) teamTab.classList.add('active');
        } else if (tab === 'data') {
            const tabs = document.querySelectorAll('.tab');
            const dataTab = document.getElementById('data-tab');
            // Find the Data tab button by its onclick attribute instead of index
            const dataTabButton = Array.from(tabs).find(t => t.getAttribute('onclick') === "switchTab('data')");
            if (dataTabButton) dataTabButton.classList.add('active');
            if (dataTab) dataTab.classList.add('active');
        }
    } catch (error) {
        console.error('Error switching tab:', error);
        showToast('Failed to switch tab. Please try again.', 'error');
    }
}
 function toggleSelectAll() {
    const selectAll = document.getElementById('select-all');
    const selectAllHeader = document.getElementById('select-all-header');
    const checkboxes = document.querySelectorAll('.lead-checkbox');
    const isChecked = selectAll ? selectAll.checked : (selectAllHeader ? selectAllHeader.checked : false);
    
    checkboxes.forEach(cb => cb.checked = isChecked);
    if (selectAllHeader) {
selectAllHeader.checked = isChecked;
    }
    
    updateSelectedCount();
}
 function updateSelectedCount() {
    const selected = document.querySelectorAll('.lead-checkbox:checked').length;
    const countElement = document.getElementById('selected-count');
    if (countElement) {
countElement.textContent = `${selected} selected`;
    }
    
    // Update select-all checkbox state
    const checkboxes = document.querySelectorAll('.lead-checkbox');
    const selectAll = document.getElementById('select-all');
    const selectAllHeader = document.getElementById('select-all-header');
    
    if (checkboxes.length > 0) {
const allChecked = selected === checkboxes.length;
const someChecked = selected > 0 && selected < checkboxes.length;

if (selectAll) {
    selectAll.checked = allChecked;
    selectAll.indeterminate = someChecked;
}
if (selectAllHeader) {
    selectAllHeader.checked = allChecked;
    selectAllHeader.indeterminate = someChecked;
}
    }
}
 // Update selected count when checkboxes change (delegated event listener)
document.addEventListener('change', function(e) {
    if (e.target.classList.contains('lead-checkbox')) {
// Update visual indicator for selected rows
const row = e.target.closest('tr');
if (row) {
    if (e.target.checked) {
        row.classList.add('lead-selected');
    } else {
        row.classList.remove('lead-selected');
    }
}
updateSelectedCount();
    }
    
    // Auto-update select all checkbox when individual checkboxes change
    if (e.target.classList.contains('lead-checkbox')) {
const checkboxes = document.querySelectorAll('.lead-checkbox');
const checked = document.querySelectorAll('.lead-checkbox:checked');
const selectAll = document.getElementById('select-all');
const selectAllHeader = document.getElementById('select-all-header');

if (checkboxes.length > 0) {
    const allChecked = checked.length === checkboxes.length;
    const someChecked = checked.length > 0 && checked.length < checkboxes.length;
    
    if (selectAll) {
        selectAll.checked = allChecked;
        selectAll.indeterminate = someChecked;
    }
    if (selectAllHeader) {
        selectAllHeader.checked = allChecked;
        selectAllHeader.indeterminate = someChecked;
    }
}
    }
});
 let editingSMSTemplateId = null;
 // SMS Template Selector Functions
function showSMSTemplateSelector(leadId, leadName, leadPhone) {
    currentLeadId = leadId;
    currentLeadName = leadName;
    currentLeadPhone = leadPhone;
    
    document.getElementById('sms-template-to').value = leadPhone || leadName || 'N/A';
    document.getElementById('sms-template-selector-modal').classList.add('active');
    
    // Load templates dynamically when modal opens
    loadSMSTemplatesForSelector();
}
 function closeSMSTemplateSelector() {
    document.getElementById('sms-template-selector-modal').classList.remove('active');
    // Clear selection
    document.querySelectorAll('.template-selector-item').forEach(item => {
item.classList.remove('selected');
    });
}
 async function loadSMSTemplatesForSelector() {
    const list = document.getElementById('sms-template-selector-list');
    if (!list) return;
    
    list.innerHTML = '<div style="text-align: center; padding: 20px; color: var(--text-light);"><i class="fas fa-spinner fa-spin"></i> Loading templates...</div>';
    
    try {
const response = await fetch('/api/sms-templates');
const result = await response.json();

if (result.success && result.templates && result.templates.length > 0) {
    list.innerHTML = '';
    
    result.templates.forEach(template => {
        const item = document.createElement('div');
        item.className = 'template-selector-item';
        item.addEventListener('click', () => {
            document.querySelectorAll('.template-selector-item').forEach(i => i.classList.remove('selected'));
            item.classList.add('selected');
            setTimeout(() => {
                closeSMSTemplateSelector();
                sendSMSWithTemplate(currentLeadId, template.message);
            }, 200);
        });
        item.innerHTML = `
            <div class="template-selector-item-name">${escapeHtml(template.name)}</div>
            <div class="template-selector-item-message">${escapeHtml(template.message)}</div>
        `;
        list.appendChild(item);
    });
    
    // Add "Assign to Team Member" option
    const assignDiv = document.createElement('div');
    assignDiv.className = 'template-selector-item';
    assignDiv.style.borderColor = '#10b981';
    assignDiv.style.background = '#f0fdf4';
    assignDiv.addEventListener('click', () => {
        closeSMSTemplateSelector();
        showAssignToTeamMemberModal();
    });
    assignDiv.innerHTML = `
        <div class="template-selector-item-name"><i class="fas fa-user-plus"></i> Assign to Team Member</div>
        <div class="template-selector-item-message">Assign this lead to a team member</div>
    `;
    list.appendChild(assignDiv);
    
    // Add custom option
    const customDiv = document.createElement('div');
    customDiv.className = 'template-selector-item template-selector-custom';
    customDiv.addEventListener('click', () => {
        closeSMSTemplateSelector();
        selectCustomSMSTemplate();
    });
    customDiv.innerHTML = `
        <div class="template-selector-item-name"><i class="fas fa-edit"></i> Custom Message</div>
        <div class="template-selector-item-message">Type your own message</div>
    `;
    list.appendChild(customDiv);
} else {
    // No templates - show assign and custom options
    list.innerHTML = '';
    
    // Add "Assign to Team Member" option
    const assignDiv = document.createElement('div');
    assignDiv.className = 'template-selector-item';
    assignDiv.style.borderColor = '#10b981';
    assignDiv.style.background = '#f0fdf4';
    assignDiv.addEventListener('click', () => {
        closeSMSTemplateSelector();
        showAssignToTeamMemberModal();
    });
    assignDiv.innerHTML = `
        <div class="template-selector-item-name"><i class="fas fa-user-plus"></i> Assign to Team Member</div>
        <div class="template-selector-item-message">Assign this lead to a team member</div>
    `;
    list.appendChild(assignDiv);
    
    const customDiv = document.createElement('div');
    customDiv.className = 'template-selector-item template-selector-custom';
    customDiv.addEventListener('click', () => {
        closeSMSTemplateSelector();
        selectCustomSMSTemplate();
    });
    customDiv.innerHTML = `
        <div class="template-selector-item-name"><i class="fas fa-edit"></i> Custom Message</div>
        <div class="template-selector-item-message">Type your own message</div>
    `;
    list.appendChild(customDiv);
    
    const emptyMsg = document.createElement('div');
    emptyMsg.style.cssText = 'text-align: center; padding: 20px; color: var(--text-light); font-size: 14px;';
    emptyMsg.innerHTML = '<i class="fas fa-info-circle"></i> No templates yet. Create one in the Messages tab.';
    list.appendChild(emptyMsg);
}
    } catch (error) {
console.error('Failed to load templates:', error);
list.innerHTML = '<div style="text-align: center; padding: 20px; color: #ef4444;"><i class="fas fa-exclamation-circle"></i> Failed to load templates</div>';
    }
}
 function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
 // selectSMSTemplate is now handled inline in loadSMSTemplatesForSelector
 function selectCustomSMSTemplate() {
    closeSMSTemplateSelector();
    document.getElementById('sms-custom-to').value = currentLeadPhone || currentLeadName || 'N/A';
    document.getElementById('sms-custom-message').value = '';
    document.getElementById('sms-custom-char-count').textContent = '0';
    document.getElementById('sms-custom-modal').classList.add('active');
}
 function closeCustomSMSModal() {
    document.getElementById('sms-custom-modal').classList.remove('active');
}
 // Quick Assign to Team (blue arrow button)
function quickAssignToTeam(leadId) {
    currentLeadId = leadId;
    loadTeamMembersForSelector();
    document.getElementById('assign-team-member-modal').classList.add('active');
}
 // Team Member Functions
function showAssignToTeamMemberModal() {
    loadTeamMembersForSelector();
    document.getElementById('assign-team-member-modal').classList.add('active');
}
 function closeAssignTeamMemberModal() {
    document.getElementById('assign-team-member-modal').classList.remove('active');
    document.getElementById('team-member-select').value = '';
}
 async function loadTeamMembersForSelector() {
    try {
const response = await fetch('/api/team-members');
const result = await response.json();

const select = document.getElementById('team-member-select');
select.innerHTML = '<option value="">-- Select a team member --</option>';

if (result.success && result.team_members && result.team_members.length > 0) {
    result.team_members.forEach(member => {
        const option = document.createElement('option');
        option.value = member.email;
        option.textContent = `${member.name || member.email} (${member.email})`;
        select.appendChild(option);
    });
} else {
    showToast('No team members found. Add team members in the Team Members tab first.', 'warning');
}
    } catch (error) {
showToast('Failed to load team members', 'error');
    }
}
 async function assignLeadToTeamMember() {
    const teamMemberEmail = document.getElementById('team-member-select').value;
    
    if (!teamMemberEmail) {
showToast('Please select a team member', 'error');
return;
    }
     const btn = document.getElementById('assign-team-member-btn');
    const originalHTML = btn.innerHTML;
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Assigning...';
     try {
const response = await fetch(`/api/leads/${currentLeadId}/assign`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ team_member_email: teamMemberEmail })
});
 const result = await response.json();
if (result.success) {
    showToast(`Lead assigned to ${teamMemberEmail} successfully!`, 'success');
    closeAssignTeamMemberModal();
    setTimeout(() => location.reload(), 1500);
} else {
    showToast(result.message || 'Failed to assign lead', 'error');
    btn.disabled = false;
    btn.innerHTML = originalHTML;
}
    } catch (error) {
showToast('An error occurred. Please try again.', 'error');
btn.disabled = false;
btn.innerHTML = originalHTML;
    }
}
 function showAddTeamMemberModal() {
    document.getElementById('team-member-email').value = '';
    document.getElementById('team-member-name').value = '';
    document.getElementById('add-team-member-modal').classList.add('active');
}
 function closeAddTeamMemberModal() {
    document.getElementById('add-team-member-modal').classList.remove('active');
}
 async function saveTeamMember() {
    const email = document.getElementById('team-member-email').value.trim();
    const name = document.getElementById('team-member-name').value.trim();
    
    if (!email) {
showToast('Email is required', 'error');
return;
    }
     const btn = document.getElementById('save-team-member-btn');
    const originalHTML = btn.innerHTML;
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Adding...';
     try {
const response = await fetch('/api/team-members', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email: email, name: name })
});
 const result = await response.json();
if (result.success) {
    showToast('Team member added successfully!', 'success');
    closeAddTeamMemberModal();
    setTimeout(() => location.reload(), 1000);
} else {
    showToast(result.message || 'Failed to add team member', 'error');
    btn.disabled = false;
    btn.innerHTML = originalHTML;
}
    } catch (error) {
showToast('An error occurred. Please try again.', 'error');
btn.disabled = false;
btn.innerHTML = originalHTML;
    }
}
 async function deleteTeamMember(memberId) {
    showConfirmDialog(
'Are you sure you want to remove this team member?',
'Remove Team Member',
'Remove',
async () => {
    try {
        const response = await fetch(`/api/team-members/${memberId}`, {
            method: 'DELETE',
            headers: { 'Content-Type': 'application/json' }
        });
        
        const result = await response.json();
        if (result.success) {
            showToast('Team member removed successfully', 'success');
            setTimeout(() => location.reload(), 1000);
        } else {
            showToast(result.message || 'Failed to remove team member', 'error');
        }
    } catch (error) {
        showToast('An error occurred. Please try again.', 'error');
    }
}
    );
}
 // Add Lead Functions
function showAddLeadModal() {
    // Reset form
    document.getElementById('add-lead-form').reset();
    document.getElementById('new-lead-status').value = 'new';
    document.getElementById('add-lead-modal').classList.add('active');
}
 function closeAddLeadModal() {
    document.getElementById('add-lead-modal').classList.remove('active');
}
 async function saveNewLead(event) {
    event.preventDefault();
    
    const name = document.getElementById('new-lead-name').value.trim();
    const email = document.getElementById('new-lead-email').value.trim();
    const message = document.getElementById('new-lead-message').value.trim();
    
    if (!name || !email || !message) {
showToast('Name, email, and message are required', 'error');
return;
    }
    
    // Validate email format
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
showToast('Please enter a valid email address', 'error');
return;
    }
    
    const leadData = {
name: name,
email: email,
phone: document.getElementById('new-lead-phone').value.trim() || null,
business: document.getElementById('new-lead-business').value.trim() || null,
message: message,
source: document.getElementById('new-lead-source').value.trim() || null,
page_url: document.getElementById('new-lead-page-url').value.trim() || null,
preferred_time: document.getElementById('new-lead-preferred-time').value.trim() || null,
status: document.getElementById('new-lead-status').value
    };
    
    const btn = document.getElementById('save-new-lead-btn');
    const originalHTML = btn.innerHTML;
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Adding...';
    
    try {
const response = await fetch('/api/leads', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(leadData)
});

const result = await response.json();

if (result.success) {
    showToast('Lead added successfully!', 'success');
    closeAddLeadModal();
    setTimeout(() => location.reload(), 1000);
} else {
    showToast(result.message || 'Failed to add lead', 'error');
    btn.disabled = false;
    btn.innerHTML = originalHTML;
}
    } catch (error) {
showToast('An error occurred. Please try again.', 'error');
btn.disabled = false;
btn.innerHTML = originalHTML;
    }
}
 // Bulk Assign to Team Members Functions
function showAssignBulkToTeamModal() {
    const selected = Array.from(document.querySelectorAll('.lead-checkbox:checked')).map(cb => parseInt(cb.value));
    if (selected.length === 0) {
showToast('Please select at least one lead', 'warning');
return;
    }
    loadTeamMembersForBulk();
    document.getElementById('assign-bulk-team-modal').classList.add('active');
}
 function closeAssignBulkTeamModal() {
    document.getElementById('assign-bulk-team-modal').classList.remove('active');
}
 async function loadTeamMembersForBulk() {
    const list = document.getElementById('bulk-team-member-list');
    if (!list) return;
    
    list.innerHTML = '<div style="text-align: center; padding: 20px; color: var(--text-light);"><i class="fas fa-spinner fa-spin"></i> Loading team members...</div>';
    
    try {
const response = await fetch('/api/team-members');
const result = await response.json();

if (result.success && result.team_members && result.team_members.length > 0) {
    list.innerHTML = '';
    
    result.team_members.forEach(member => {
        const item = document.createElement('div');
        item.style.cssText = 'display: flex; align-items: center; gap: 12px; padding: 12px; border-radius: 8px; margin-bottom: 8px; background: var(--bg-light); cursor: pointer; transition: background 0.2s;';
        item.onmouseover = () => item.style.background = '#f0f7ff';
        item.onmouseout = () => item.style.background = 'var(--bg-light)';
        
        item.innerHTML = `
            <input type="checkbox" class="bulk-team-checkbox" value="${escapeHtml(member.email)}" id="bulk-team-${member.id}" style="width: 20px; height: 20px; cursor: pointer; accent-color: var(--primary-blue);">
            <label for="bulk-team-${member.id}" style="cursor: pointer; flex: 1; font-size: 14px; color: var(--text-primary);">
                <div style="font-weight: 600;">${escapeHtml(member.name || member.email)}</div>
                <div style="font-size: 12px; color: var(--text-secondary);">${escapeHtml(member.email)}</div>
            </label>
        `;
        list.appendChild(item);
    });
} else {
    list.innerHTML = '<div style="text-align: center; padding: 20px; color: var(--text-light);"><i class="fas fa-info-circle"></i> No team members found. Add team members in the Team Members tab first.</div>';
}
    } catch (error) {
list.innerHTML = '<div style="text-align: center; padding: 20px; color: #ef4444;"><i class="fas fa-exclamation-circle"></i> Failed to load team members</div>';
    }
}
 async function assignBulkLeadsToTeam() {
    const selectedLeads = Array.from(document.querySelectorAll('.lead-checkbox:checked')).map(cb => parseInt(cb.value));
    if (selectedLeads.length === 0) {
showToast('Please select at least one lead', 'warning');
return;
    }
    
    const selectedTeamMembers = Array.from(document.querySelectorAll('.bulk-team-checkbox:checked')).map(cb => cb.value);
    if (selectedTeamMembers.length === 0) {
showToast('Please select at least one team member', 'warning');
return;
    }
     const btn = document.getElementById('assign-bulk-team-btn');
    const originalHTML = btn.innerHTML;
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Assigning...';
     try {
let assignedCount = 0;
let errorCount = 0;

// Assign each lead to each selected team member
for (const leadId of selectedLeads) {
    for (const teamEmail of selectedTeamMembers) {
        try {
            const response = await fetch(`/api/leads/${leadId}/assign`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ team_member_email: teamEmail })
            });
            
            const result = await response.json();
            if (result.success) {
                assignedCount++;
            } else {
                errorCount++;
            }
        } catch (error) {
            errorCount++;
        }
    }
}

if (assignedCount > 0) {
    showToast(`Successfully assigned ${assignedCount} lead(s) to team member(s)!`, 'success');
    closeAssignBulkTeamModal();
    setTimeout(() => location.reload(), 1500);
} else {
    showToast('Failed to assign leads. Please try again.', 'error');
    btn.disabled = false;
    btn.innerHTML = originalHTML;
}
    } catch (error) {
showToast('An error occurred. Please try again.', 'error');
btn.disabled = false;
btn.innerHTML = originalHTML;
    }
}
 async function sendSMSWithTemplate(leadId, message) {
    if (!message || !message.trim()) {
showToast('Message is required', 'error');
return;
    }
     showToast('Sending SMS...', 'info', 2000);
     try {
// Get lead data for personalization (backend will handle placeholders)
const response = await fetch(`/api/leads/${leadId}/sms`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message: message })
});
 const result = await response.json();
if (result.success) {
    showToast('SMS sent successfully!', 'success');
    setTimeout(() => location.reload(), 1500);
} else {
    showToast(result.message || 'Failed to send SMS', 'error');
}
    } catch (error) {
showToast('An error occurred. Please try again.', 'error');
    }
}
 async function sendCustomSMS() {
    const message = document.getElementById('sms-custom-message').value.trim();
    
    if (!message) {
showToast('SMS message is required. Please enter a message.', 'error');
return;
    }
    
    if (message.length > 1600) {
showToast('SMS messages must be 1600 characters or less (Twilio limit)', 'error');
return;
    }
     const btn = document.getElementById('send-custom-sms-btn');
    const originalHTML = btn.innerHTML;
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Sending...';
     try {
const response = await fetch(`/api/leads/${currentLeadId}/sms`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message: message })
});
 const result = await response.json();
if (result.success) {
    showToast('SMS sent successfully!', 'success');
    closeCustomSMSModal();
} else {
    showToast(result.message || 'Failed to send SMS', 'error');
    btn.disabled = false;
    btn.innerHTML = originalHTML;
}
    } catch (error) {
showToast('An error occurred. Please try again.', 'error');
btn.disabled = false;
btn.innerHTML = originalHTML;
    }
}

function showSMSAllModal() {
    const selected = Array.from(document.querySelectorAll('.lead-checkbox:checked')).map(cb => parseInt(cb.value));
    if (selected.length === 0) {
showToast('Please select at least one lead', 'warning');
return;
    }
    // Reset SMS fields
    document.getElementById('bulk-sms-message').value = '';
    document.getElementById('bulk-sms-char-count').textContent = '0';
    document.getElementById('bulk-sms-template-select').value = '';
    document.getElementById('sms-all-modal').classList.add('active');
}
 function closeSMSAllModal() {
    document.getElementById('sms-all-modal').classList.remove('active');
}

function loadSMSTemplate() {
    const select = document.getElementById('sms-template-select');
    const selectedOption = select.options[select.selectedIndex];
    if (selectedOption.value) {
const message = selectedOption.getAttribute('data-message');
document.getElementById('sms-message').value = message;
const count = message.length;
document.getElementById('sms-char-count').textContent = count;
document.getElementById('sms-char-count').style.color = count > 1600 ? '#ef4444' : 'var(--text-secondary)';
    }
}

function loadBulkSMSTemplate() {
    const select = document.getElementById('bulk-sms-template-select');
    const selectedOption = select.options[select.selectedIndex];
    if (selectedOption.value) {
const message = selectedOption.getAttribute('data-message');
document.getElementById('bulk-sms-message').value = message;
const count = message.length;
document.getElementById('bulk-sms-char-count').textContent = count;
document.getElementById('bulk-sms-char-count').style.color = count > 1600 ? '#ef4444' : 'var(--text-secondary)';
    }
}

function showCreateSMSTemplateModal() {
    editingSMSTemplateId = null;
    document.getElementById('sms-template-modal-title').textContent = 'New SMS Template';
    document.getElementById('sms-template-form').reset();
    document.getElementById('sms-template-char-count').textContent = '0';
    document.getElementById('sms-template-modal').classList.add('active');
}
 function closeSMSTemplateModal() {
    document.getElementById('sms-template-modal').classList.remove('active');
    editingSMSTemplateId = null;
}
 async function editSMSTemplate(templateId) {
    try {
const response = await fetch('/api/sms-templates');
const result = await response.json();
const template = result.templates.find(t => t.id === templateId);

if (template) {
    editingSMSTemplateId = templateId;
    document.getElementById('sms-template-modal-title').textContent = 'Edit SMS Template';
    document.getElementById('sms-template-name').value = template.name;
    document.getElementById('sms-template-message').value = template.message;
    document.getElementById('sms-template-type').value = template.template_type;
    const count = template.message.length;
    document.getElementById('sms-template-char-count').textContent = count;
    document.getElementById('sms-template-char-count').style.color = count > 1600 ? '#ef4444' : 'var(--text-secondary)';
    document.getElementById('sms-template-modal').classList.add('active');
}
    } catch (error) {
showToast('Failed to load template', 'error');
    }
}
 async function saveSMSTemplate(event) {
    event.preventDefault();
    
    const message = document.getElementById('sms-template-message').value.trim();
    if (message.length > 1600) {
showToast('SMS messages must be 1600 characters or less (Twilio limit)', 'error');
return;
    }
    
    const name = document.getElementById('sms-template-name').value.trim();
    if (!name) {
showToast('Template name is required', 'error');
return;
    }
    
    const data = {
name: name,
message: message,
template_type: document.getElementById('sms-template-type').value
    };
    
    try {
let response;
if (editingSMSTemplateId) {
    response = await fetch(`/api/sms-templates/${editingSMSTemplateId}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
    });
} else {
    response = await fetch('/api/sms-templates', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data)
    });
}

const result = await response.json();
if (result.success) {
    showToast('Template saved successfully!', 'success');
    closeSMSTemplateModal();
    setTimeout(() => location.reload(), 1000);
} else {
    showToast(result.message || 'Failed to save template', 'error');
}
    } catch (error) {
showToast('An error occurred. Please try again.', 'error');
    }
}
 async function deleteSMSTemplate(templateId) {
    showConfirmDialog(
'Are you sure you want to delete this template? This action cannot be undone.',
'Delete Template',
'Delete',
async () => {
    try {
        const response = await fetch(`/api/sms-templates/${templateId}`, {
            method: 'DELETE',
            headers: { 'Content-Type': 'application/json' }
        });
        
        const result = await response.json();
        if (result.success) {
            showToast('Template deleted successfully', 'success');
            setTimeout(() => location.reload(), 1000);
        } else {
            showToast(result.message || 'Failed to delete template', 'error');
        }
    } catch (error) {
        showToast('An error occurred. Please try again.', 'error');
    }
}
    );
}

// Character counter for SMS
// Column visibility management
const defaultVisibleColumns = ['date', 'name', 'email', 'phone', 'status'];
const allColumns = ['date', 'name', 'email', 'phone', 'message', 'business', 'source', 'page-url', 'preferred-time', 'status'];
 function loadColumnPreferences() {
    const saved = localStorage.getItem('leadColumns');
    if (saved) {
try {
    return JSON.parse(saved);
} catch (e) {
    return defaultVisibleColumns;
}
    }
    return defaultVisibleColumns;
}
 function saveColumnPreferences(columns) {
    localStorage.setItem('leadColumns', JSON.stringify(columns));
}
 function toggleColumn(columnName) {
    const checkbox = document.getElementById(`col-${columnName}`);
    if (!checkbox) return;
    
    const isVisible = checkbox.checked;
    
    // Show/hide table columns (desktop)
    const ths = document.querySelectorAll(`th[data-column="${columnName}"]`);
    const tds = document.querySelectorAll(`td[data-column="${columnName}"]`);
    
    ths.forEach(th => {
th.style.display = isVisible ? 'table-cell' : 'none';
    });
    
    tds.forEach(td => {
// On mobile, we still show/hide but maintain the card layout
if (window.innerWidth <= 768) {
    td.style.display = isVisible ? 'block' : 'none';
} else {
    td.style.display = isVisible ? 'table-cell' : 'none';
}
    });
    
    // Save preferences
    const visibleColumns = Array.from(document.querySelectorAll('#column-selector-dropdown input[type="checkbox"]:checked'))
.map(cb => cb.getAttribute('data-column'))
.filter(col => col); // Remove nulls
    saveColumnPreferences(visibleColumns);
}
 function initializeColumns() {
    const visibleColumns = loadColumnPreferences();
    
    // Set checkboxes
    allColumns.forEach(col => {
const checkbox = document.getElementById(`col-${col}`);
if (checkbox) {
    checkbox.checked = visibleColumns.includes(col);
    toggleColumn(col);
}
    });
}
 function toggleColumnSelector() {
    const dropdown = document.getElementById('column-selector-dropdown');
    if (dropdown) {
dropdown.classList.toggle('active');
    }
}
 // Close dropdown when clicking outside
document.addEventListener('click', function(event) {
    const selector = document.querySelector('.column-selector');
    const dropdown = document.getElementById('column-selector-dropdown');
    if (selector && dropdown && !selector.contains(event.target)) {
dropdown.classList.remove('active');
    }
    const teamSelector = document.querySelector('#team-tab .column-selector');
    const teamDropdown = document.getElementById('team-column-selector-dropdown');
    if (teamSelector && teamDropdown && !teamSelector.contains(event.target)) {
teamDropdown.classList.remove('active');
    }
});
 // Team Column Functions
function toggleTeamColumnSelector() {
    const dropdown = document.getElementById('team-column-selector-dropdown');
    if (dropdown) {
dropdown.classList.toggle('active');
    }
}
 function toggleTeamColumn(column) {
    const checkbox = document.getElementById(`team-col-${column}`);
    const isVisible = checkbox.checked;
    
    // Show/hide team member card fields
    const teamMembers = document.querySelectorAll('[data-team-member-id]');
    teamMembers.forEach(card => {
if (column === 'name') {
    const nameElement = card.querySelector('.template-item-name');
    if (nameElement) {
        nameElement.style.display = isVisible ? 'block' : 'none';
    }
} else if (column === 'email') {
    const emailElement = card.querySelector('.template-item-type');
    if (emailElement) {
        emailElement.style.display = isVisible ? 'block' : 'none';
    }
}
    });
}
 // Handle window resize for column visibility
let resizeTimer;
window.addEventListener('resize', function() {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(function() {
// Re-apply column visibility on resize (desktop only)
if (window.innerWidth > 600) {
    allColumns.forEach(col => {
        const checkbox = document.getElementById(`col-${col}`);
        if (checkbox) {
            const isVisible = checkbox.checked;
            const ths = document.querySelectorAll(`th[data-column="${col}"]`);
            const tds = document.querySelectorAll(`td[data-column="${col}"]`);
            ths.forEach(th => {
                th.style.display = isVisible ? 'table-cell' : 'none';
            });
            tds.forEach(td => {
                td.style.display = isVisible ? 'table-cell' : 'none';
            });
        }
    });
}
    }, 250);
});
 document.addEventListener('DOMContentLoaded', function() {
    // Initialize column visibility
    initializeColumns();
    
    // Initialize selected count and visual indicators
    document.querySelectorAll('.lead-checkbox').forEach(checkbox => {
const row = checkbox.closest('tr');
if (row && checkbox.checked) {
    row.classList.add('lead-selected');
}
    });
    updateSelectedCount();
    const smsMessage = document.getElementById('sms-message');
    const smsCharCount = document.getElementById('sms-char-count');
    const bulkSmsMessage = document.getElementById('bulk-sms-message');
    const bulkSmsCharCount = document.getElementById('bulk-sms-char-count');
    const smsTemplateMessage = document.getElementById('sms-template-message');
    const smsTemplateCharCount = document.getElementById('sms-template-char-count');
    
    if (smsMessage && smsCharCount) {
smsMessage.addEventListener('input', function() {
    const count = this.value.length;
    smsCharCount.textContent = count;
    smsCharCount.style.color = count > 1600 ? '#ef4444' : 'var(--text-secondary)';
});
    }
    
    if (bulkSmsMessage && bulkSmsCharCount) {
bulkSmsMessage.addEventListener('input', function() {
    const count = this.value.length;
    bulkSmsCharCount.textContent = count;
    bulkSmsCharCount.style.color = count > 1600 ? '#ef4444' : 'var(--text-secondary)';
});
    }
    
    if (smsTemplateMessage && smsTemplateCharCount) {
smsTemplateMessage.addEventListener('input', function() {
    const count = this.value.length;
    smsTemplateCharCount.textContent = count;
    smsTemplateCharCount.style.color = count > 1600 ? '#ef4444' : 'var(--text-secondary)';
});
    }
    
    const afterFormMessage = document.getElementById('after-form-sms-message');
    const afterFormCharCount = document.getElementById('after-form-char-count');
    if (afterFormMessage && afterFormCharCount) {
afterFormMessage.addEventListener('input', function() {
    const count = this.value.length;
    afterFormCharCount.textContent = count;
    afterFormCharCount.style.color = count > 1600 ? '#ef4444' : 'var(--text-secondary)';
});
    }
     // Character counter for custom SMS modal
    const customSmsMessage = document.getElementById('sms-custom-message');
    const customSmsCharCount = document.getElementById('sms-custom-char-count');
    if (customSmsMessage && customSmsCharCount) {
customSmsMessage.addEventListener('input', function() {
    const count = this.value.length;
    customSmsCharCount.textContent = count;
    customSmsCharCount.style.color = count > 1600 ? '#ef4444' : 'var(--text-secondary)';
});
    }
});

// After-form SMS is always enabled (required) - no toggle needed
function toggleAfterFormSMS() {
    // This function is kept for compatibility but does nothing
    // After-form SMS is always enabled and required
}

async function saveAfterFormSMS() {
    // After-form SMS is always enabled (required)
    const message = document.getElementById('after-form-sms-message').value.trim();
    
    if (!message) {
showToast('SMS message is required. Please enter a message.', 'error');
return;
    }
    
    if (message.length > 1600) {
showToast('SMS messages must be 1600 characters or less (Twilio limit)', 'error');
return;
    }
    
    const btn = document.getElementById('save-after-form-btn');
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Saving...';
    
    try {
const response = await fetch('/api/user/after-form-sms', {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        enabled: true,  // Always enabled
        message: message
    })
});

const result = await response.json();
if (result.success) {
    showToast('Configuration saved successfully!', 'success');
    setTimeout(() => location.reload(), 1000);
} else {
    showToast(result.message || 'Failed to save configuration', 'error');
    btn.disabled = false;
    btn.innerHTML = '<i class="fas fa-save"></i> Save Configuration';
}
    } catch (error) {
showToast('An error occurred. Please try again.', 'error');
btn.disabled = false;
btn.innerHTML = '<i class="fas fa-save"></i> Save Configuration';
    }
}

// Legacy sendSMS function (kept for compatibility, but template selector is preferred)
async function sendSMS() {
    const message = document.getElementById('sms-message')?.value.trim();
    if (!message) {
showToast('Please enter a message', 'error');
return;
    }
    if (message.length > 1600) {
showToast('SMS messages must be 1600 characters or less (Twilio limit)', 'error');
return;
    }
    
    const btn = document.getElementById('send-sms-btn');
    if (btn) {
btn.disabled = true;
btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Sending...';
    }
    
    try {
const response = await fetch(`/api/leads/${currentLeadId}/sms`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message: message })
});

const result = await response.json();

if (result.success) {
    showToast('SMS sent successfully!', 'success');
    if (document.getElementById('sms-modal')) {
        document.getElementById('sms-modal').classList.remove('active');
    }
    setTimeout(() => location.reload(), 1000);
} else {
    showToast(result.message || 'Failed to send SMS', 'error');
    if (btn) {
        btn.disabled = false;
        btn.innerHTML = '<i class="fas fa-paper-plane"></i> Send SMS';
    }
}
    } catch (error) {
showToast('An error occurred. Please try again.', 'error');
if (btn) {
    btn.disabled = false;
    btn.innerHTML = '<i class="fas fa-paper-plane"></i> Send SMS';
}
    }
}

async function sendBulkSMS() {
    const message = document.getElementById('bulk-sms-message').value.trim();
    if (!message) {
showToast('Please enter a message', 'error');
return;
    }
    if (message.length > 1600) {
showToast('SMS messages must be 1600 characters or less (Twilio limit)', 'error');
return;
    }
    
    const selected = Array.from(document.querySelectorAll('.lead-checkbox:checked')).map(cb => parseInt(cb.value));
    if (selected.length === 0) {
showToast('Please select at least one lead', 'warning');
return;
    }
    
    const btn = document.getElementById('send-bulk-sms-btn');
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Sending...';
    
    try {
const response = await fetch('/api/leads/bulk-sms', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        lead_ids: selected,
        message: message
    })
});

const result = await response.json();

if (result.success) {
    showToast(`SMS sent to ${result.sent_count} lead(s)!`, 'success');
    closeSMSAllModal();
    setTimeout(() => location.reload(), 1000);
} else {
    showToast(result.message || 'Failed to send SMS', 'error');
    btn.disabled = false;
    btn.innerHTML = '<i class="fas fa-paper-plane"></i> Send to Selected Leads';
}
    } catch (error) {
showToast('An error occurred. Please try again.', 'error');
btn.disabled = false;
btn.innerHTML = '<i class="fas fa-paper-plane"></i> Send to Selected Leads';
    }
}
  let emailType = 'custom'; // 'custom' or 'review'
 function showEmailAllModal() {
    const selected = Array.from(document.querySelectorAll('.lead-checkbox:checked')).map(cb => parseInt(cb.value));
    if (selected.length === 0) {
showToast('Please select at least one lead', 'warning');
return;
    }
    emailType = 'custom';
    setEmailType('custom');
    document.getElementById('bulk-email-subject').value = '';
    document.getElementById('bulk-email-body').value = '';
    document.getElementById('email-all-modal').classList.add('active');
}
 function closeEmailAllModal() {
    document.getElementById('email-all-modal').classList.remove('active');
}
 function setEmailType(type) {
    emailType = type;
    const customBtn = document.getElementById('email-type-custom');
    const reviewBtn = document.getElementById('email-type-review');
    const customForm = document.getElementById('custom-email-form');
    const reviewForm = document.getElementById('review-email-form');
    
    if (type === 'custom') {
customBtn.style.background = 'var(--primary-blue)';
customBtn.style.color = 'white';
reviewBtn.style.background = '#e5e7eb';
reviewBtn.style.color = '#374151';
customForm.style.display = 'block';
reviewForm.style.display = 'none';
    } else {
customBtn.style.background = '#e5e7eb';
customBtn.style.color = '#374151';
reviewBtn.style.background = 'var(--primary-blue)';
reviewBtn.style.color = 'white';
customForm.style.display = 'none';
reviewForm.style.display = 'block';
    }
}
 async function sendBulkCustomEmail() {
    const subject = document.getElementById('bulk-email-subject').value.trim();
    const body = document.getElementById('bulk-email-body').value.trim();
    
    if (!subject || !body) {
showToast('Please enter both subject and message', 'error');
return;
    }
    
    const selected = Array.from(document.querySelectorAll('.lead-checkbox:checked')).map(cb => parseInt(cb.value));
    if (selected.length === 0) {
showToast('Please select at least one lead', 'warning');
return;
    }
    
    const btn = document.getElementById('send-custom-bulk-btn');
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Sending...';
    
    try {
const response = await fetch('/api/leads/bulk-email', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        lead_ids: selected,
        subject: subject,
        message: body
    })
});

const result = await response.json();

if (result.success) {
    showToast(`Emails sent to ${result.sent_count} lead(s)!`, 'success');
    closeEmailAllModal();
    setTimeout(() => location.reload(), 1000);
} else {
    showToast(result.message || 'Failed to send emails', 'error');
    btn.disabled = false;
    btn.innerHTML = '<i class="fas fa-paper-plane"></i> Send to Selected Leads';
}
    } catch (error) {
showToast('An error occurred. Please try again.', 'error');
btn.disabled = false;
btn.innerHTML = '<i class="fas fa-paper-plane"></i> Send to Selected Leads';
    }
}
 async function sendBulkReviewEmail() {
    const selected = Array.from(document.querySelectorAll('.lead-checkbox:checked')).map(cb => parseInt(cb.value));
    if (selected.length === 0) {
showToast('Please select at least one lead', 'warning');
return;
    }
    
    const btn = document.getElementById('send-review-bulk-btn');
    btn.disabled = true;
    btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Sending...';
    
    // Default review request template - Aesthetic and professional
    const reviewSubject = "We'd love your feedback, {name}! â­";
    const reviewBody = `Hi {name},

Thank you for choosing us! We hope you're happy with our service.

If you have a moment, we'd greatly appreciate a quick review. Your feedback helps us improve and helps others find us too.

You can leave a review here:
{review_url}

Thank you so much for your time!

Best regards,
{user_name}`;
    
    try {
const response = await fetch('/api/leads/bulk-email', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        lead_ids: selected,
        subject: reviewSubject,
        message: reviewBody
    })
});

const result = await response.json();

if (result.success) {
    showToast(`Review requests sent to ${result.sent_count} lead(s)!`, 'success');
    closeEmailAllModal();
    setTimeout(() => location.reload(), 1000);
} else {
    showToast(result.message || 'Failed to send emails', 'error');
    btn.disabled = false;
    btn.innerHTML = '<i class="fas fa-star"></i> Send Review Request to Selected Leads';
}
    } catch (error) {
showToast('An error occurred. Please try again.', 'error');
btn.disabled = false;
btn.innerHTML = '<i class="fas fa-star"></i> Send Review Request to Selected Leads';
    }
}
 async function updateStatus(leadId, newStatus) {
    try {
const response = await fetch(`/api/leads/${leadId}/status`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ status: newStatus })
});

const result = await response.json();
if (result.success) {
    showToast('Status updated successfully', 'success');
    setTimeout(() => location.reload(), 500);
} else {
    showToast(result.message || 'Failed to update status', 'error');
}
    } catch (error) {
showToast('An error occurred. Please try again.', 'error');
    }
}
 // Lead Details Functions
async function openLeadDetails(leadId) {
    try {
// Fetch lead data from API for accuracy
const response = await fetch(`/api/leads/${leadId}`, {
    method: 'GET',
    headers: { 'Content-Type': 'application/json' }
});

let leadData;
if (response.ok) {
    const result = await response.json();
    if (result.success && result.lead) {
        leadData = result.lead;
        // Format date
        if (leadData.created_at) {
            const date = new Date(leadData.created_at);
            leadData.date = date.toLocaleString();
        }
    }
}

// Fallback to extracting from DOM if API fails
if (!leadData) {
    const leadRow = document.querySelector(`tr[data-lead-id="${leadId}"]`);
    if (!leadRow) {
        showToast('Lead not found', 'error');
        return;
    }
     const cells = leadRow.querySelectorAll('td');
    const getCellValue = (index, useTitle = false) => {
        const cell = cells[index];
        if (!cell) return 'â€”';
        if (useTitle && cell.getAttribute('title')) return cell.getAttribute('title');
        const link = cell.querySelector('a');
        if (link) return link.textContent.trim() || link.href || 'â€”';
        return cell.textContent.trim() || 'â€”';
    };
    
    leadData = {
        id: leadId,
        date: getCellValue(1) || 'N/A',
        name: getCellValue(2) || 'N/A',
        email: cells[3]?.querySelector('a')?.textContent.trim() || cells[3]?.textContent.trim() || 'N/A',
        phone: cells[4]?.querySelector('a')?.textContent.trim() || cells[4]?.textContent.trim() || 'â€”',
        message: getCellValue(5, true) || 'â€”',
        business: getCellValue(6) || 'â€”',
        source: getCellValue(7) || 'â€”',
        pageUrl: cells[8]?.querySelector('a')?.href || getCellValue(8) || 'â€”',
        preferredTime: getCellValue(9) || 'â€”',
        status: cells[10]?.querySelector('select')?.value || 'new'
    };
}
 // Build the details HTML - mobile-friendly, spacious layout
const detailsHTML = `
    <div style="display: grid; gap: 16px; padding: 0;">
        <div style="background: var(--bg-white); border: 1px solid var(--border-color); border-radius: 12px; padding: 20px;">
            <div style="display: flex; align-items: flex-start; justify-content: space-between; margin-bottom: 16px; flex-wrap: wrap; gap: 12px;">
                <h3 style="margin: 0; font-size: 22px; color: var(--text-primary); font-weight: 700; line-height: 1.3;">${escapeHtml(leadData.name)}</h3>
                <span class="stat-tag" style="background: ${leadData.status === 'new' ? '#fef3c7' : leadData.status === 'contacted' ? '#d1fae5' : leadData.status === 'converted' ? '#dbeafe' : '#f3f4f6'}; color: ${leadData.status === 'new' ? '#92400e' : leadData.status === 'contacted' ? '#065f46' : leadData.status === 'converted' ? '#1e40af' : '#374151'}; padding: 8px 14px; border-radius: 8px; text-transform: capitalize; font-size: 13px; font-weight: 600;">${leadData.status}</span>
            </div>
            <div style="font-size: 14px; color: var(--text-secondary); display: flex; align-items: center; gap: 8px;">
                <i class="fas fa-calendar"></i> <span>${leadData.date}</span>
            </div>
        </div>
         <div style="background: var(--bg-white); border: 1px solid var(--border-color); border-radius: 12px; padding: 20px;">
            <div style="font-weight: 700; color: var(--text-primary); margin-bottom: 20px; font-size: 16px; letter-spacing: 0.02em;">Contact Information</div>
            <div style="display: grid; gap: 20px;">
                <div>
                    <div style="font-size: 12px; font-weight: 600; color: var(--text-light); text-transform: uppercase; margin-bottom: 8px; letter-spacing: 0.05em;">Email</div>
                    <div style="font-size: 16px; word-break: break-word;"><a href="mailto:${escapeHtml(leadData.email)}" class="link-primary" style="font-weight: 500;">${escapeHtml(leadData.email)}</a></div>
                </div>
                ${leadData.phone && leadData.phone !== 'â€”' ? `
                <div>
                    <div style="font-size: 12px; font-weight: 600; color: var(--text-light); text-transform: uppercase; margin-bottom: 8px; letter-spacing: 0.05em;">Phone</div>
                    <div style="font-size: 16px;"><a href="tel:${escapeHtml(leadData.phone)}" class="link-primary" style="font-weight: 500;">${escapeHtml(leadData.phone)}</a></div>
                </div>
                ` : ''}
                ${leadData.business && leadData.business !== 'â€”' ? `
                <div>
                    <div style="font-size: 12px; font-weight: 600; color: var(--text-light); text-transform: uppercase; margin-bottom: 8px; letter-spacing: 0.05em;">Business</div>
                    <div style="font-size: 16px; color: var(--text-primary); font-weight: 500;">${escapeHtml(leadData.business)}</div>
                </div>
                ` : ''}
            </div>
        </div>
         <div style="background: var(--bg-white); border: 1px solid var(--border-color); border-radius: 12px; padding: 20px;">
            <div style="font-weight: 700; color: var(--text-primary); margin-bottom: 20px; font-size: 16px; letter-spacing: 0.02em;">Message</div>
            <div style="font-size: 15px; color: var(--text-primary); line-height: 1.7; white-space: pre-wrap; word-wrap: break-word; padding: 16px; background: var(--bg-light); border-radius: 8px;">${escapeHtml(leadData.message || 'â€”')}</div>
        </div>
         <div style="background: var(--bg-white); border: 1px solid var(--border-color); border-radius: 12px; padding: 20px;">
            <div style="font-weight: 700; color: var(--text-primary); margin-bottom: 20px; font-size: 16px; letter-spacing: 0.02em;">Additional Information</div>
            <div style="display: grid; gap: 20px;">
                ${leadData.source && leadData.source !== 'â€”' ? `
                <div>
                    <div style="font-size: 12px; font-weight: 600; color: var(--text-light); text-transform: uppercase; margin-bottom: 8px; letter-spacing: 0.05em;">Source</div>
                    <div style="font-size: 15px; color: var(--text-primary);">${escapeHtml(leadData.source)}</div>
                </div>
                ` : ''}
                ${leadData.preferredTime && leadData.preferredTime !== 'â€”' ? `
                <div>
                    <div style="font-size: 12px; font-weight: 600; color: var(--text-light); text-transform: uppercase; margin-bottom: 8px; letter-spacing: 0.05em;">Preferred Time</div>
                    <div style="font-size: 15px; color: var(--text-primary);">${escapeHtml(leadData.preferredTime)}</div>
                </div>
                ` : ''}
                ${leadData.pageUrl && leadData.pageUrl !== 'â€”' && leadData.pageUrl.startsWith('http') ? `
                <div>
                    <div style="font-size: 12px; font-weight: 600; color: var(--text-light); text-transform: uppercase; margin-bottom: 8px; letter-spacing: 0.05em;">Page URL</div>
                    <div style="font-size: 14px; word-break: break-all;"><a href="${escapeHtml(leadData.pageUrl)}" target="_blank" class="link-primary">${escapeHtml(leadData.pageUrl)}</a></div>
                </div>
                ` : ''}
            </div>
        </div>
         <div style="display: flex; gap: 12px; padding-top: 16px; border-top: 1px solid var(--border-color); flex-wrap: wrap;">
            <button class="btn btn-primary" style="flex: 1; min-width: 140px;" onclick="closeLeadDetailsModal(); quickAssignToTeam(${leadId})">
                <i class="fas fa-user-plus"></i> Assign to Team
            </button>
            <button class="btn btn-secondary" style="flex: 1; min-width: 140px;" onclick="closeLeadDetailsModal()">
                Close
            </button>
        </div>
    </div>
`;
 document.getElementById('lead-details-content').innerHTML = detailsHTML;
document.getElementById('lead-details-modal').classList.add('active');
    } catch (error) {
console.error('Error opening lead details:', error);
showToast('Failed to load lead details: ' + error.message, 'error');
    }
}
 function closeLeadDetailsModal() {
    document.getElementById('lead-details-modal').classList.remove('active');
}
 async function deleteLead(leadId) {
    showConfirmDialog(
'Are you sure you want to delete this lead? This action cannot be undone.',
'Delete Lead',
'Delete',
async () => {
    try {
        const response = await fetch(`/api/leads/${leadId}`, {
            method: 'DELETE',
            headers: { 'Content-Type': 'application/json' }
        });
        
        const result = await response.json();
        if (result.success) {
            showToast('Lead deleted successfully', 'success');
            setTimeout(() => location.reload(), 1000);
        } else {
            showToast(result.message || 'Failed to delete lead', 'error');
        }
    } catch (error) {
        showToast('An error occurred. Please try again.', 'error');
    }
}
    );
}
// Close modals when clicking outside
document.addEventListener('DOMContentLoaded', function() {
    try {
        document.querySelectorAll('.modal').forEach(modal => {
            try {
                modal.addEventListener('click', function(e) {
                    if (e.target === this) {
                        this.classList.remove('active');
                    }
                });
            } catch (err) {
                console.error('Error setting up modal click handler:', err);
            }
        });
    } catch (error) {
        console.error('Error in DOMContentLoaded:', error);
    }
});