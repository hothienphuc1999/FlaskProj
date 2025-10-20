$(document).ready(function () {
    M.AutoInit();
    $('select').formSelect();
    $('.datepicker').datepicker({
        format: "yyyy-mm-dd",
        firstDay: 1
    });
    $('#update_ctvp_btn').click(function (event) {
        event.preventDefault(); // ngăn link chuyển trang
        update_ctvp();
    });
});

function formatDate(d) {
    let y = d.getFullYear();
    let m = ("0" + (d.getMonth() + 1)).slice(-2);
    let day = ("0" + d.getDate()).slice(-2);
    return `${y}-${m}-${day}`;
}
function get_date_query(selectedDate) {
    let query = "";
    if (selectedDate) {
        query = `AND CTVP.NGAY_VI_PHAM = "${selectedDate}"`
    }
    return query;
}
function get_date_of_week_query(selectedDate) {
    let query = "";
    if (selectedDate) {
        let selected = new Date(selectedDate);
        let start = new Date(selectedDate);
        let day = selected.getDay();
        let diffToMonday = (day === 0 ? -6 : 1 - day);
        start.setDate(selected.getDate() + diffToMonday);
        let end = new Date(start);
        end.setDate(start.getDate() + 6);
        query = `AND CTVP.NGAY_VI_PHAM BETWEEN "${formatDate(start)}" AND "${formatDate(end)}"`
    }
    return query;
}
function get_date_of_month_query(selectedDate) {
    let query = "";
    if (selectedDate) {
        let selected = new Date(selectedDate);
        let start = new Date(selected.getFullYear(), selected.getMonth(), 1);
        let end = new Date(selected.getFullYear(), selected.getMonth() + 1, 0);
        query = `AND CTVP.NGAY_VI_PHAM BETWEEN "${formatDate(start)}" AND "${formatDate(end)}"`
    }
    return query;
}
function search_button_clicked() {
    const class_id = $("#search_by_class").val();
    const option_date = $("#option_date_select").val();
    const date = $("#search_by_date").val();
    let opt1 = "";
    if (class_id)
        opt1 = `AND L.ID_LOP = ${class_id}`

    let opt2 = "";
    if (option_date == "0")
        opt2 = get_date_query(date)
    else if (option_date == "1")
        opt2 = get_date_of_week_query(date)
    else if (option_date == 2)
        opt2 = get_date_of_month_query(date)

    load_chi_tiet_vi_pham(opt1, opt2)
}
function load_chi_tiet_vi_pham(opt1, opt2) {
    $.ajax({
        url: "/fault-detail",
        method: "POST",
        data: { opt1: opt1, opt2: opt2 },
        success: function (response) {
            let select = $('#ds_vi_pham_tbody');
            select.html(response.table_fault);
        },
        error: function (jqXHR, textStatus, errorThrown) {
            displayError(jqXHR, textStatus, errorThrown)
        }
    });
}

function danh_muc_selected() {
    const id = $("#danh_muc_select").val();
    if (!id) {
        displayCustomHTMLToast("Chưa chọn danh mục");
        return;
    }

    $.ajax({
        url: "/category",
        method: "POST",
        data: { id_danh_muc: id },
        success: function (response) {
            let select = $('#hinh_thuc_vi_pham_select');
            select.html(response.html);
            M.FormSelect.init(select[0]);
            $("#hinh_thuc_vi_pham_select").trigger("change");
        },
        error: function (jqXHR, textStatus, errorThrown) {
            displayError(jqXHR, textStatus, errorThrown)
        }
    });
}

function hinh_thuc_vi_pham_selected() {
    $("#dien_giai").val("");
    const id = $("#hinh_thuc_vi_pham_select").val();
    if (!id) {
        $("#score").val("");
        displayCustomHTMLToast("Chưa chọn hình thức vi phạm");
        return;
    }

    $.ajax({
        url: "/category-detail-score",
        method: "POST",
        data: { id_hinh_thuc: id },
        success: function (response) {
            $("#score").val(response.score);
        },
        error: function (jqXHR, textStatus, errorThrown) {
            displayError(jqXHR, textStatus, errorThrown)
        }
    });
}

function vi_pham_range_selected() {
    const value = $("#vi_pham_range_select").val();
    if (value === "Cá nhân") {
        $("#student_name").prop("disabled", false);
    } else {
        $("#student_name").val("");
        $("#student_name").prop("disabled", true);
    }
}
var displayCustomHTMLToast = function (message) {
    var toastHTML = `<span>${message}</span>`;
    M.toast({ html: toastHTML });
}
// var displayCallbackHTMLToast = function (message, noitif) {
//     var toastHTML = `<span>${message}</span><button class="btn-flat toast-action">Undo</button>`;
//     M.toast({ html: toastHTML, completeCallback: function(){alert(noitif)}});
// }
function release_checkpoint_sql(){
    $.ajax({
        url: "/commit",
        method: "POST",
        success: function (response) {
            console.log(response.status)
        },
        error: function (jqXHR, textStatus, errorThrown) {
            displayError(jqXHR, textStatus, errorThrown)
        }
    });
}
function hide_toast_btn_click(){
    var toastElement = document.querySelector('.toast');
    var toastInstance = M.Toast.getInstance(toastElement);
    toastInstance.dismiss();
    undo_checkpoint_sql();
}
function undo_checkpoint_sql(){
    $.ajax({
        url: "/rollback",
        method: "POST",
        success: function (response) {
            console.log(response.status)
        },
        error: function (jqXHR, textStatus, errorThrown) {
            displayError(jqXHR, textStatus, errorThrown)
        }
    });
}
function add_ctvp() {
    $('#id_vi_pham').val("");
    displayCustomHTMLToast("Mời nhập dữ liệu");
    $("#update_ctvp_btn").removeClass("disabled");
    ////luu data bang ham update_ctvp()
}

function edit_ctvp(id) {
    if (!id) {
        $("#score").val("");
        displayCustomHTMLToast("Chưa chọn chi tiết vi phạm");
        return;
    }
    $("#update_ctvp_btn").removeClass("disabled");
    $.ajax({
        url: "/edit-fault",
        method: "POST",
        data: { id: id },
        success: function (response) {
            $('#id_vi_pham').val(response.fault_row[0]);
            $('#class_name').val(response.fault_row[1]);
            $('#class_name').formSelect();

            if (response.fault_row[2] == "Cả lớp") {
                $('#vi_pham_range_select').val("Cả lớp");
                $('#vi_pham_range_select').formSelect();
                $("#student_name").prop("disabled", true);
                $("#student_name").val("");
            } else {
                $('#vi_pham_range_select').val("Cá nhân");
                $('#vi_pham_range_select').formSelect();
                $("#student_name").prop("disabled", false);
                $("#student_name").val(response.fault_row[2]);
            }

            let instance = M.Datepicker.getInstance(document.getElementById('vi_pham_date'));
            instance.setDate(new Date(response.fault_row[3]));
            instance.gotoDate(new Date(response.fault_row[3]));
            $('#vi_pham_date').val(instance.toString());
            M.updateTextFields();

            $('#danh_muc_select').val(response.fault_row[4]);
            $('#danh_muc_select').formSelect();

            let select = $('#hinh_thuc_vi_pham_select');
            select.html(response.html);
            M.FormSelect.init(select[0]);
            $('#hinh_thuc_vi_pham_select').val(response.fault_row[5]);
            $('#hinh_thuc_vi_pham_select').formSelect();

            $('#score').val(response.fault_row[7]);
            $('#dien_giai').val(response.fault_row[8]);
        },
        error: function (jqXHR, textStatus, errorThrown) {
            displayError(jqXHR, textStatus, errorThrown)
        }
    });
}
function get_ctvp_data(){
    const id_chu_the = $('#id_vi_pham').val();
    let ten_doi_tuong = "";
    if ($('#vi_pham_range_select').val() == "Cả lớp") {
        ten_doi_tuong = "Cả lớp";
    } else {
        ten_doi_tuong = $("#student_name").val();
    }
    const id_lop = $('#class_name').val();
    const id_vi_pham = $('#hinh_thuc_vi_pham_select').val();
    const ngay_vi_pham = $('#vi_pham_date').val();
    const dien_giai = $('#dien_giai').val();
    const diem_vi_pham = $('#score').val();
    let data = {
        id_chu_the: id_chu_the,
        ten_doi_tuong: ten_doi_tuong,
        id_lop: id_lop,
        id_vi_pham: id_vi_pham,
        ngay_vi_pham: ngay_vi_pham,
        dien_giai: dien_giai,
        diem_vi_pham: parseFloat(diem_vi_pham)
    }
    return data
}
function check_validate(){
    const studentName = $('#student_name').val()?.trim() || "";
    const vi_pham_date = $('#vi_pham_date').val()?.trim() || "";
    const score = $('#score').val()?.trim() || "";
    let err = [];
    if ($('#vi_pham_range_select').val() == "Cá nhân" && !studentName) {
        err.push("Chưa thêm tên học sinh vi phạm");
    }
    if (!$('#class_name').val()){
        err.push("Chưa chọn lớp vi phạm");
    }
    if (!$('#hinh_thuc_vi_pham_select').val()){
        err.push("Chưa chọn hình thức vi phạm");
    }
     if (!vi_pham_date){
        err.push("Chưa chọn ngày vi phạm");
    }
    if (!Number.isFinite(parseFloat(score))){
        err.push("Chưa nhập điểm vi phạm");
    }
    return err;
}
function update_ctvp() {
    let id_chu_the = $('#id_vi_pham').val();
    let err = check_validate();
    if (err.length > 0) {
        err.forEach((item, index) => {
            displayCustomHTMLToast(item);
        });
        return;
    }
    if (!id_chu_the) {
        $.ajax({
            url: "/load-id-hs",
            method: "POST",
            success: function (response) {
                let new_data = get_ctvp_data();
                new_data['id_chu_the'] = parseInt(response.max_id_subject);

                $.ajax({
                    url: "/insert-fault",
                    method: "POST",
                    contentType: 'application/json',
                    data: JSON.stringify(new_data),
                    success: function (response) {
                        var toastHTML = `<span>${response.status}</span><button class="btn-flat toast-action" onclick="hide_toast_btn_click()">Undo</button>`;
                        M.toast({
                            html: toastHTML,
                            completeCallback: function () {
                                release_checkpoint_sql();
                            }
                        });
                    },
                    error: function (jqXHR, textStatus, errorThrown) {
                        displayError(jqXHR, textStatus, errorThrown)
                    }
                });
                $("#update_ctvp_btn").addClass("disabled");
            },
            error: function (jqXHR, textStatus, errorThrown) {
            displayError(jqXHR, textStatus, errorThrown)
        }
        });
        return;
    }
    const new_data = get_ctvp_data()
    $.ajax({
        url: "/update-fault",
        method: "POST",
        contentType: 'application/json',
        data: JSON.stringify(new_data),
        success: function (response) {
            var toastHTML = `<span>${response.status}</span><button class="btn-flat toast-action" onclick="hide_toast_btn_click()">Undo</button>`;
            M.toast({
                html: toastHTML,
                completeCallback: function () {
                    release_checkpoint_sql()
                }
            });
        },
        error: function (jqXHR, textStatus, errorThrown) {
            displayError(jqXHR, textStatus, errorThrown)
        }
    });
    $("#update_ctvp_btn").addClass("disabled");
}

function delete_ctvp(id) {
    $.ajax({
        url: "/delete-fault",
        method: "POST",
        data: {id: id},
        success: function (response) {
            var toastHTML = `<span>${response.status}</span><button class="btn-flat toast-action" onclick="hide_toast_btn_click()">Undo</button>`;
            M.toast({
                html: toastHTML,
                completeCallback: function () {
                    release_checkpoint_sql()
                }
            });
        },
        error: function (jqXHR, textStatus, errorThrown) {
            displayError(jqXHR, textStatus, errorThrown)
        }
    });
}
function shutdown_server(){
    $.ajax({
        url: "/shutdown",
        method: "GET",
        success: function (response) {
            displayCustomHTMLToast(response.status);
        },
        error: function (jqXHR, textStatus, errorThrown) {
            displayError(jqXHR, textStatus, errorThrown)
        }
    });
}
function displayError(jqXHR, textStatus, errorThrown){
    if (jqXHR.status === 0) {
        displayCustomHTMLToast("Không thể kết nối tới server (ERR_CONNECTION_REFUSED?)");
    } else {
        alert("Lỗi HTTP " + jqXHR.status + ": " + errorThrown);
    }
}
function get_all_date_of_week(selectedDate) {
    let date = [];
    if (selectedDate) {
        let selected = new Date(selectedDate);
        let start = new Date(selectedDate);
        let day = selected.getDay();
        let diffToMonday = (day === 0 ? -6 : 1 - day);
        start.setDate(selected.getDate() + diffToMonday);
        for (let i = 0; i < 5; i++) {
            let d = new Date(start);
            d.setDate(start.getDate() + i);
            date.push(formatDate(d))
        }
    }
    return date;
}

function create_xsl_file() {
    const selectedDate = $("#search_by_date").val();
    if (!selectedDate) {
        displayCustomHTMLToast("Chua chon ngay")
        return;
    }
    let date_list = get_all_date_of_week(selectedDate);

    $.ajax({
        url: "/export-score",
        method: "POST",
        contentType: 'application/json',
        data: JSON.stringify(date_list),
        success: function (response) {
            var toastHTML = `<span>${response.status}</span>`;
            M.toast({
                html: toastHTML
            });
        },
        error: function (jqXHR, textStatus, errorThrown) {
            displayError(jqXHR, textStatus, errorThrown)
        }
    });
}        
        

    // const new_data = get_ctvp_data()
    // $.ajax({
    //     url: "/update-fault",
    //     method: "POST",
    //     contentType: 'application/json',
    //     data: JSON.stringify(new_data),
    //     success: function (response) {
    //         var toastHTML = `<span>${response.status}</span><button class="btn-flat toast-action" onclick="hide_toast_btn_click()">Undo</button>`;
    //         M.toast({
    //             html: toastHTML,
    //             completeCallback: function () {
    //                 release_checkpoint_sql()
    //             }
    //         });
    //     },
    //     error: function (jqXHR, textStatus, errorThrown) {
    //         displayError(jqXHR, textStatus, errorThrown)
    //     }
    // });
