/** Nhãn tiếng Việt — không viết tắt trên giao diện */

export const VAI_TRO: Record<string, string> = {
  admin: "Quản trị viên",
  thu_kho: "Thủ kho",
  ky_thuat: "Nhân viên kỹ thuật",
  lab: "Phòng kiểm nghiệm",
  attp: "Bộ phận an toàn thực phẩm",
  ql_nm: "Quản lý nhà máy",
};

export const LOAI_VAT_TU: Record<string, string> = {
  NVL: "Nguyên liệu",
  TP: "Thành phẩm",
  BTP: "Bán thành phẩm",
};

export const TRANG_THAI_ME: Record<string, string> = {
  draft: "Nháp",
  approved: "Đã duyệt",
  running: "Đang sản xuất",
  done: "Hoàn thành",
  cancelled: "Đã hủy",
};

export const KET_QUA_CCP: Record<string, string> = {
  pass: "Đạt",
  fail: "Không đạt",
  pending: "Chờ kiểm tra",
};

export const TRANG_THAI_YCMH: Record<string, string> = {
  pending: "Chờ xử lý",
  approved: "Đã duyệt",
  ordered: "Đã đặt hàng",
  received: "Đã nhập kho",
  cancelled: "Đã hủy",
};

export const HUONG_TRUY_XUAT: Record<string, string> = {
  NVL: "Nguyên liệu",
  TP: "Thành phẩm",
};

export const LOAI_KIEM_NGHIEM: Record<string, string> = {
  GC: "Sắc ký khí",
  C14: "Chỉ số C14",
  tCA: "Hàm lượng t-CA",
};

export const TEN_THUC_THE: Record<string, string> = {
  stock_batch: "Lô hàng kho",
  stock_movement: "Phiếu nhập xuất kho",
  production_order: "Mẻ sản xuất",
  lab_test: "Kết quả kiểm nghiệm",
  gc_import: "Kết quả sắc ký khí",
  purchase_request: "Yêu cầu mua hàng",
  corrective_action: "Hành động khắc phục",
  material: "Vật tư",
  supplier: "Nhà cung cấp",
  user: "Tài khoản người dùng",
};

export const HANH_DONG_AUDIT: Record<string, string> = {
  RECEIPT: "Nhập kho",
  ISSUE: "Xuất kho",
  CREATE: "Tạo mới",
  DELETE: "Xóa",
  PASSWORD_RESET: "Cấp lại mật khẩu",
  UPDATE: "Cập nhật",
  APPROVE: "Duyệt",
  CANCEL: "Hủy",
  START: "Bắt đầu sản xuất",
  OPERATION: "Ghi điểm kiểm soát 2",
  COMPLETE: "Hoàn thành mẻ",
  MIXING: "Pha trộn",
  LAB_TEST: "Kiểm nghiệm",
  PURCHASE_REQ: "Yêu cầu mua hàng",
  CORRECTIVE: "Hành động khắc phục",
  QUALITY_TRANSITION: "Chuyển trạng thái chất lượng",
  QUALITY_SIGN: "Ký chứng nhận giải phóng",
  CAPA_TRANSITION: "Chuyển trạng thái khắc phục",
  PURCHASE_APPROVE: "Duyệt phiếu mua",
  PURCHASE_CANCEL: "Hủy phiếu mua",
  GC_IMPORT: "Nhập kết quả sắc ký khí",
  QR_VIEW: "Xem hộ chiếu QR",
  QR_ISSUE: "Tạo mã QR hộ chiếu",
  LOCK: "Khóa tài khoản",
  UNLOCK: "Mở khóa tài khoản",
};

/** Mã trạng thái còn lưu trong mô tả nhật ký cũ. */
const TRANG_THAI_MO_TA: Record<string, string> = {
  quarantine: "Chờ xử lý",
  sampling: "Đang lấy mẫu",
  under_test: "Đang kiểm nghiệm",
  awaiting_release: "Chờ phê duyệt",
  released: "Đã giải phóng",
  rejected: "Từ chối",
  retest: "Kiểm nghiệm lại",
  open: "Đang mở",
  investigating: "Đang điều tra",
  action_pending: "Chờ hành động",
  verification: "Chờ xác minh",
  closed: "Đã đóng",
  pass: "Đạt",
  fail: "Không đạt",
  pending: "Chờ kiểm tra",
};

export function nhan(map: Record<string, string>, ma: string): string {
  return map[ma] ?? ma;
}

export function dichMoTaAudit(text: string): string {
  if (!text) return text;
  return text.replace(
    /\b(awaiting_release|action_pending|under_test|quarantine|investigating|verification|sampling|released|rejected|retest|closed|pending|open|pass|fail)\b/g,
    (token) => TRANG_THAI_MO_TA[token] ?? token,
  );
}
