# GL-MT5000（Brume 3）在线编译 — ImmortalWrt

用 GitHub Actions 把两个未合并的上游 PR 打到 ImmortalWrt master 上，产出 `glinet_gl-mt5000` 固件。

## 用法
1. 新建/使用一个仓库，把本目录内容推到根目录（`.github/workflows/build-gl-mt5000.yml`、`scripts/patch-board.py`）。
2. 仓库 Settings → Actions 允许运行；Actions 页面选 *Build ImmortalWrt GL-MT5000* → Run workflow。
3. 跑完（约 1.5~3 小时）在 Artifacts 里下 `immortalwrt-gl-mt5000-<run>`，里面有 sysupgrade/factory 镜像 + SHA256SUMS。

## 打了哪些补丁（实测在 ImmortalWrt master 上干净应用）
- **#27052**（RTL8366UB DSA 驱动 + MediaTek native special tag）：整包 `git apply --3way`，全部 hunk 可应用，产出
  - `target/linux/generic/pending-6.18/795-10-net-dsa-realtek-add-rtl8366ub.patch`
  - `target/linux/generic/pending-6.18/795-11-net-mediatek-use-native-dsa-special-tags.patch`
- **#24237**（MT5000 板级）：只白名单 5 项，其余 hunk 会让 `config-6.18`/`02_network` 冲突：
  - `dts/mt7987a-glinet-gl-mt5000.dts`（新增）
  - `image/filogic.mk`（Device 定义）
  - `filogic/config-6.18`（3 行 REALTEK DSA 配置，`CONFIG_NET_DSA_REALTEK_RTL8366UB=y`）
  - `filogic/base-files/lib/upgrade/platform.sh`
  - `generic/pending-6.18/999-90-*.patch`（PPE offload，必须排在 797 系列之后，靠 999-90 编号保证）
- `scripts/patch-board.py` 补 `board.d/02_network` 的 `glinet,gl-mt5000` 分支（该 hunk 上游改的是别的分支位置，直接应用会冲突），并逐项断言上面所有改动真的落地——任一项不满足直接失败，不出半残固件。

## 已知风险
- 999-90 那个内核补丁的上下文取自 6.18.68 附近；ImmortalWrt 若改过 `mtk_ppe_offload.c`，`make` 会在 patch 阶段报错。报错就把该 `--include` 去掉重跑（DSA 交换本身不受影响，只是少了 PPE 硬件加速）。
- `DEVICE_PACKAGES` 里的 `mt7987-2p5g-phy-firmware`：ImmortalWrt 其它 filogic 机型也在用，树里存在；若某次 defconfig 报未知包再处理。
- MT5000 无 WiFi，镜像里不带无线驱动属正常。
- 从 GL 原厂固件直接刷：优先用 U-Boot/tftp，原厂 Web UI 对第三方 sysupgrade 的校验不一定通过。
