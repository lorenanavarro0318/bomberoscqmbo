// static/erp/js/listborrador.js
$(function () {
  $('#data').DataTable({
    responsive: true,
    autoWidth: false,
    destroy: true,
    deferRender: true,
    ajax: {
      url: window.location.pathname,
      type: 'POST',
      data: { action: 'searchdata' },
      dataSrc: ''
    },
    columns: [
      { data: 'correlativo' },        // id InformeServicio base
      { data: 'tipo' },               // "Rescate" o "Incendio"

      // ----- FECHA: mostrar solo dd-mm-aaaa; ordenar por timestamp
      {
        // acepta 'fecha_creación' o 'fecha_creacion'
        data: function (row) {
          return (row['fecha_creación'] !== undefined)
            ? row['fecha_creación']
            : row['fecha_creacion'];
        },
        render: function (data, type) {
          if (!data) return '';

          // Acepta ISO con T o con espacio, o epoch numérico
          const d = (typeof data === 'number')
            ? new Date(data)
            : new Date(String(data).replace(' ', 'T'));

          if (type === 'display' || type === 'filter') {
            const dd = String(d.getDate()).padStart(2, '0');
            const mm = String(d.getMonth() + 1).padStart(2, '0');
            const yyyy = d.getFullYear();
            return `${dd}-${mm}-${yyyy}`;
          }
          // Para ordenar/buscar usa valor numérico
          return d.getTime();
        }
      },

      { data: 'id' }                  // columna para botones
    ],
    columnDefs: [
      {
        targets: [-1],
        className: 'text-center',
        orderable: false,
        render: function (data, type, row) {
          const editUrl = (row.tipo === 'Rescate')
            ? `/erp/informes/rescate/update/${row.informe_id}/`
            : `/erp/informes/incendio/update/${row.informe_id}/`;

          const deleteUrl = `/erp/informes/delete/${row.id}/`;

          const pdfUrl = (row.tipo === 'Rescate')
            ? `/erp/informes/rescate/pdf/${row.informe_id}/`
            : `/erp/informes/incendio/pdf/${row.informe_id}/`;

          let buttons = '';
          buttons += `<a href="${editUrl}" class="btn btn-warning btn-xs btn-flat" title="Editar"><i class="fas fa-edit"></i></a> `;
          buttons += `<a href="${deleteUrl}" class="btn btn-danger btn-xs btn-flat" title="Eliminar"><i class="fas fa-trash-alt"></i></a> `;
          buttons += `<a href="${pdfUrl}" class="btn btn-info btn-xs btn-flat" target="_blank" title="PDF"><i class="fas fa-file-pdf"></i></a>`;
          return buttons;
        }
      }
    ],
    initComplete: function () {}
  });
});
