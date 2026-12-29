// Validates a string as a dotted-quad IPv4 address
function isValidIP(val) {
    if (!val) return false;
    var parts = val.split('.');
    if (parts.length !== 4) return false;
    return parts.every(function(p) {
        var n = parseInt(p, 10);
        return p !== '' && !isNaN(n) && n >= 0 && n <= 255;
    });
}

// Attach inline validation — marks field red and shows message on blur
function attachValidation(inputId, errId, allowEmpty) {
    var input = document.getElementById(inputId);
    var err   = document.getElementById(errId);
    if (!input || !err) return;

    input.addEventListener('blur', function() {
        var val = input.value.trim();
        var empty = val === '';
        if (allowEmpty && empty) {
            input.classList.remove('invalid');
            err.style.display = 'none';
            return;
        }
        var valid = !empty && isValidIP(val);
        input.classList.toggle('invalid', !valid);
        err.style.display = valid ? 'none' : 'block';
    });
}

attachValidation('ip',            'ip-err',     false);
attachValidation('subnet',        'subnet-err', false);
attachValidation('gateway',       'gateway-err', false);
attachValidation('preferred_dns', 'dns1-err',   false);
attachValidation('alternate_dns', 'dns2-err',   true);  // optional — blank is fine

// Block form submission if any IP field is invalid
document.getElementById('ip-form').addEventListener('submit', function(e) {
    var fields = [
        { id: 'ip',            errId: 'ip-err',      allowEmpty: false },
        { id: 'subnet',        errId: 'subnet-err',  allowEmpty: false },
        { id: 'gateway',       errId: 'gateway-err', allowEmpty: false },
        { id: 'preferred_dns', errId: 'dns1-err',    allowEmpty: false },
        { id: 'alternate_dns', errId: 'dns2-err',    allowEmpty: true  }
    ];

    var ok = true;
    fields.forEach(function(f) {
        var input = document.getElementById(f.id);
        var err   = document.getElementById(f.errId);
        var val   = input.value.trim();
        var empty = val === '';

        if (f.allowEmpty && empty) return;

        if (empty || !isValidIP(val)) {
            input.classList.add('invalid');
            if (err) err.style.display = 'block';
            ok = false;
        }
    });

    if (!ok) e.preventDefault();
});

document.querySelectorAll('.delete-profile').forEach(function(form) {
    form.addEventListener('submit', function(event) {
        if (!confirm('Delete profile for ' + form.elements.ssid.value + '?')) {
            event.preventDefault();
        }
    });
});
