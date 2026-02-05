import os
from binaryninja import *


class ExportAssemblyPlugin(BackgroundTaskThread):
    def __init__(self, bv, output_dir):
        super(ExportAssemblyPlugin, self).__init__("Exporting Functions to Assembly Files")
        self.bv = bv
        self.output_dir = output_dir

    def run(self):
        base_filename = os.path.basename(self.bv.file.filename)
        final_export_dir = os.path.join(self.output_dir, base_filename)

        try:
            os.makedirs(final_export_dir, exist_ok=True)
        except Exception as e:
            log_error(f"Directory creation failed: {e}\n")
            return

        func_count = 0
        log_info(f"Starting export to: {final_export_dir}\n")

        try:
            for func in self.bv.functions:

                safe_name = func.name
                invalid_chars = '<>:"|?*\\/'
                for char in invalid_chars:
                    safe_name = safe_name.replace(char, "_")

                output_file_path = os.path.join(final_export_dir, f"{safe_name}.asm")

                try:
                    with open(output_file_path, "w", encoding="utf-8") as f:
                        f.write(f"; Function: {func.name}\n")
                        f.write(f"; Start Address: {hex(func.start)}\n")
                        f.write(f"; Source Binary: {base_filename}\n")
                        f.write("; ==========================================\n\n")

                        if hasattr(func, 'basic_blocks'):
                            for block in func.basic_blocks:
                                if hasattr(block, 'disassembly_text'):
                                    # --- Binary Ninja 5.1 适配 ---
                                    for line in block.disassembly_text:
                                        addr = line.address
                                        addr_str = hex(addr)
                                        instr_text = "".join([str(t) for t in line.tokens])

                                        f.write(f"{addr_str}  {instr_text}\n")

                except Exception as e:
                    log_error(f"Failed to export function {func.name}: {e}\n")
                    import traceback
                    log_error(traceback.format_exc())
                    continue

                func_count += 1
                self.progress = f"Exported: {safe_name}"

        except Exception as main_e:
            log_error(f"Critical error: {main_e}\n")
            import traceback
            log_error(traceback.format_exc())

        log_info(f"Export Complete. Total functions: {func_count}\n")

        try:
            from binaryninja.interaction import show_message_box
            show_message_box("Success", f"Exported {func_count} functions to:\n{final_export_dir}")
        except:
            pass


def export_all_asm(bv):

    try:

        chosen_dir = get_directory_name_input("Select Directory to Export ASM")
    except Exception as e:
        log_error(f"Failed to open directory dialog: {e}\n")
        return

    if chosen_dir:
        thread = ExportAssemblyPlugin(bv, chosen_dir)
        thread.start()
    else:
        log_info("Export cancelled by user.\n")


PluginCommand.register(
    "Export All Functions to ASM Files",
    "Select a directory and export every function's assembly code with addresses (Stable)",
    export_all_asm
)
