function formatDateTime(str) {
    if (!str) return '-';
    return str.replace('T', ' ').substring(0, 19);
}

function formatFileSize(bytes) {
    if (!bytes) return '-';
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / 1024 / 1024).toFixed(1) + ' MB';
}

function showToast(msg, type) {
    type = type || 'success';
    var bg = type === 'success' ? 'bg-success' : 'bg-danger';
    var html = '<div class="toast align-items-center text-white ' + bg + ' border-0 show position-fixed bottom-0 end-0 m-3" role="alert" style="z-index:9999">' +
        '<div class="d-flex"><div class="toast-body">' + msg + '</div>' +
        '<button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button></div></div>';
    var el = $(html).appendTo('body');
    setTimeout(function() { el.remove(); }, 3000);
}

function statusBadge(status) {
    var map = {
        'active': 'success', 'enabled': 'success', 'completed': 'success', 'done': 'success',
        'pending': 'warning', 'running': 'primary',
        'failed': 'danger', 'disabled': 'secondary', 'saved': 'info'
    };
    var color = map[status] || 'secondary';
    return '<span class="badge bg-' + color + '">' + (status || '-') + '</span>';
}

function getFormData(formId) {
    var data = {};
    $('#' + formId).serializeArray().forEach(function(item) {
        data[item.name] = item.value;
    });
    return data;
}
