// static/clavesactos/js/list.js
$(function () {
  const $table = $('#data');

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
      { "data": "clave" },
      { "data": "significado" },
      { "data": "id" } // opciones
    ],
    columnDefs: [
      {
        targets: [-1],
        className: 'text-center',
        orderable: false,
        render: function (data, type, row) {
          let buttons = '';
          buttons += '<a href="/erp/clavesactos/update/' + row.id + '/" class="btn btn-warning btn-xs btn-flat"><i class="fas fa-edit"></i></a> ';
          buttons += '<a href="#" class="btn btn-danger btn-xs btn-flat btn-delete" data-url="/erp/clavesactos/delete/' + row.id + '/"><i class="fas fa-trash-alt"></i></a>';
          return buttons;
        }
      }
    ],
    initComplete: function (settings, json) {}
  });

  // CSRF desde el <meta> del template
  const csrftoken = document.querySelector('meta[name="csrf-token"]').getAttribute('content');

  // Eliminar (delegado)
  $(document).on('click', '.btn-delete', function (e) {
    e.preventDefault();
    const url = $(this).data('url');

    const parameters = new FormData();
    parameters.append('csrfmiddlewaretoken', csrftoken);

    submit_with_ajax(
      url,
      'Notificación',
      '¿Estás seguro de eliminar este registro?',
      parameters,
      function () {
        $table.DataTable().ajax.reload(null, false);
        // o redirigir: location.href = window.LIST_URL_GLOBAL;
      }
    );
  });
});
