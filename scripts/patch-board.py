#!/usr/bin/env python3
"""GL-MT5000 板级收尾：补 board.d/02_network 映射，并校验 #24237 白名单补丁真的落地。

用法： python3 patch-board.py <immortalwrt 源码根>
幂等：已经存在就跳过；锚点找不到直接非 0 退出（宁可失败，不要产出半残固件）。
"""
import pathlib
import sys

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")

BOARD_NET = ROOT / "target/linux/mediatek/filogic/base-files/etc/board.d/02_network"
# 02_network 里这块 case 的分支最终是：ucidef_set_interfaces_lan_wan "lan1 lan2" eth1
# （lan1/lan2 来自 RTL8366UB 的 DSA 口，WAN = gmac1/eth1）
ANCHOR = "\tmercusys,h90x-v1|\\"
INSERT = "\tglinet,gl-mt5000|\\"


def fix_02_network() -> None:
    text = BOARD_NET.read_text()
    if INSERT in text:
        print(f"[skip] {BOARD_NET} 已含 glinet,gl-mt5000")
        return
    lines = text.splitlines(keepends=True)
    for i, line in enumerate(lines):
        if line.rstrip("\n") == ANCHOR:
            lines.insert(i, INSERT + "\n")
            BOARD_NET.write_text("".join(lines))
            print(f"[ok] 在 {ANCHOR.strip()} 前插入 {INSERT.strip()}（第 {i + 1} 行）")
            return
    sys.exit(f"[FAIL] 02_network 里找不到锚点 {ANCHOR!r}，请手动确认该分支位置")


def need(path: str, needle: str, minimum: int = 1) -> None:
    p = ROOT / path
    if not p.exists():
        sys.exit(f"[FAIL] 缺文件 {path}")
    n = p.read_text(errors="replace").count(needle)
    if n < minimum:
        sys.exit(f"[FAIL] {path} 里 {needle!r} 只出现 {n} 次（期望 >= {minimum}）")
    print(f"[ok] {path}: {needle} x{n}")


def main() -> None:
    fix_02_network()
    need("target/linux/mediatek/image/filogic.mk",
         "define Device/glinet_gl-mt5000")
    need("target/linux/mediatek/image/filogic.mk",
         "TARGET_DEVICES += glinet_gl-mt5000")
    need("target/linux/mediatek/dts/mt7987a-glinet-gl-mt5000.dts",
         'compatible = "glinet,gl-mt5000"')
    need("target/linux/mediatek/filogic/config-6.18",
         "CONFIG_NET_DSA_REALTEK_RTL8366UB=y")
    need("target/linux/mediatek/filogic/base-files/lib/upgrade/platform.sh",
         "glinet,gl-mt5000|", 2)
    need("target/linux/generic/pending-6.18/999-90-net-mediatek-rtl8366ub-ppe-offload.patch",
         "DSA_TAG_PROTO_RTL8366UB_8021Q")
    need("target/linux/generic/pending-6.18/795-10-net-dsa-realtek-add-rtl8366ub.patch",
         "rtl8366ub")
    print("全部校验通过")


if __name__ == "__main__":
    main()
