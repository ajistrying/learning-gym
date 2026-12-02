grep -E '^[^ ]+ (ERROR|error) .*code=E[0-9]{4}( |$)' /srv/app/app.log | grep -v healthcheck > ~/errors
