"use strict";

document.addEventListener("show.bs.modal", function (event) {
    const modal = event.target;
    const trigger = event.relatedTarget;

    if (
        !(modal instanceof HTMLElement) ||
        modal.id !== "modal-eliminar-producto" ||
        !(trigger instanceof HTMLElement)
    ) {
        return;
    }

    const formulario = modal.querySelector("#form-eliminar-producto");
    const descripcion = modal.querySelector("#descripcion-producto-a-eliminar");
    const clave = modal.querySelector("#clave-producto-a-eliminar");
    const accion = trigger.getAttribute("data-action");

    if (!(formulario instanceof HTMLFormElement) || !descripcion || !clave || !accion) {
        console.error("No se pudo preparar la confirmación de eliminación.");
        return;
    }

    formulario.action = accion;
    descripcion.textContent = trigger.getAttribute("data-producto-descripcion") || "";
    clave.textContent = trigger.getAttribute("data-producto-clave") || "";
});
