// static/erp/js/list.js
$(function () {
    const $table = $('#data');

    // 1) Inicializa DataTable
    $table.DataTable({
        responsive: true,
        autoWidth: false,
        destroy: true,
        deferRender: true,
        ajax: {
            url: window.location.pathname,
            type: 'POST',
            data: { 'action': 'searchdata' },
            dataSrc: ""
        },
        columns: [

            {"data": "nombre"},
            {"data": "direccion"},
            {"data": "telefono"},
            {"data": "comandante"},
            {"data": "ubicacion"},
            {"data": "id"},
        ],
        columnDefs: [
           
            {
                targets: [-1],
                class: 'text-center',
                orderable: false,
                render: function (data, type, row) {
                    var buttons = '<a href="/erp/compania/update/' + row.id + '/" class="btn btn-warning btn-xs btn-flat"><i class="fas fa-edit"></i></a> ';
                    buttons += '<a href="#" class="btn btn-danger btn-xs btn-flat btn-delete" data-url="/erp/compania/delete/' + row.id + '/"><i class="fas fa-trash-alt"></i></a>';
                    return buttons;
                }
            },
        ],
        initComplete: function (settings, json) {}
    });

    // 2) Token CSRF desde el <meta> del template
    const csrftoken = document.querySelector('meta[name="csrf-token"]').getAttribute('content');

    // 3) Click en botón eliminar (delegado porque las filas son dinámicas)
    $(document).on('click', '.btn-delete', function (e) {
        e.preventDefault();
        const url = $(this).data('url');

        const parameters = new FormData();
        parameters.append('csrfmiddlewaretoken', csrftoken);

        submit_with_ajax(
            url,
            'Notificación',
            '¿Estas seguro de eliminar el siguiente registro?',
            parameters,
            function () {
                // Recargar la tabla sin perder la página actual
                $table.DataTable().ajax.reload(null, false);
                // O si prefieres redirigir:
                // location.href = window.LIST_URL_GLOBAL;
            }
        );
    });
});
