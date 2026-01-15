#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
商品唯一识别码提取脚本
根据商品标题提取唯一识别码
"""

import re
import os
import csv


def extract_product_code(title):
    """
    从商品标题中提取唯一识别码
    
    规则分析：
    1. 大部分商品在"Onick"或"Oinck"后面有型号代码
    2. 型号代码格式多样：数字+字母、字母+数字、字母+连字符+数字等
    3. 特殊处理：系列名称+规格的组合
    """
    # 保存原始标题用于特殊处理
    original_title = title
    
    # 移除前缀标记（如"25新款"、"全新升级"、"【停产】"等）
    title = re.sub(r'^.*?(?=欧尼卡|Onick)', '', title, flags=re.IGNORECASE)
    title = re.sub(r'^【.*?】', '', title)
    
    # 统一处理大小写
    title_lower = title.lower()
    
    # 查找"Onick"或"Oinck"的位置（不区分大小写）
    onick_match = re.search(r'(?:onick|oinck)', title_lower)
    if not onick_match:
        # 如果没有找到Onick，尝试直接查找型号代码
        # 特殊处理：AM-999G WIFI版
        if 'AM-999G' in title.upper() and ('WIFI' in title.upper() or 'WIFI' in title):
            return 'AM-999G-WIFI'
        return extract_code_direct(title)
    
    # 获取Onick后面的部分
    after_onick = title[onick_match.end():].strip()
    
    # 特殊处理：保护盒/防护罩（需要加上后缀区分）
    if '保护盒' in after_onick or '防护罩' in after_onick:
        # 先提取基础型号
        base_code = extract_base_code(after_onick.replace('保护盒', '').replace('防护罩', '').replace('防止动物破坏', ''))
        if base_code:
            return f"{base_code}-保护盒"
    
    # 特殊处理：S60系列（区分不同功能版本）
    if 'S60' in after_onick.upper():
        if '双筒防抖望远镜' in after_onick:
            return 'S60-双筒'
        elif '昼夜两用双目双筒' in after_onick:
            return 'S60-双目双筒'
        elif '昼夜两用双筒防抖' in after_onick:
            return 'S60-双筒防抖'
        return 'S60'
    
    # 特殊处理：黑鹰10x42ED（区分带LRF和不带LRF）
    if '黑鹰10x42ED' in after_onick or '10x42ED' in after_onick:
        if 'LRF' in after_onick.upper():
            return '黑鹰10x42ED-LRF'
        return '黑鹰10x42ED'
    
    # 特殊处理：20-60x82ED（区分带Wifi和不带Wifi）
    if '20-60x82ED' in after_onick or '20-60X82ED' in after_onick.upper():
        if 'WIFI' in after_onick.upper() or 'WIFI' in original_title.upper():
            return '20-60x82ED-WIFI'
        return '20-60x82ED'
    
    # 特殊处理：360AS（区分不同用途）
    if '360AS' in after_onick.upper():
        if '数维激光测控系统' in after_onick or '电力部门' in after_onick:
            return '360AS-电力版'
        return '360AS'
    
    # 特殊处理：BD80ED/BD80HD（区分带Wifi和不带Wifi）
    if 'BD80ED' in after_onick.upper():
        if 'WIFI' in after_onick.upper() or 'WIFI' in original_title.upper():
            return 'BD80ED-WIFI'
        return 'BD80ED'
    if 'BD80HD' in after_onick.upper():
        if 'WIFI' in after_onick.upper() or 'WIFI' in original_title.upper():
            return 'BD80HD-WIFI'
        return 'BD80HD'
    
    # 特殊处理：AM-950（区分不同配置）
    if 'AM-950' in after_onick.upper():
        if '保护盒' in after_onick or '保护罩' in after_onick:
            return 'AM-950-保护盒'
        elif '不带彩信' in after_onick:
            return 'AM-950-普通版'
        elif '带彩信' in after_onick or '带GPS' in after_onick:
            return 'AM-950-彩信GPS'
        return 'AM-950'
    
    # 特殊处理：AM-999（区分不同配置）
    if 'AM-999' in after_onick.upper() and 'AM-999G' not in after_onick.upper() and 'AM-999V' not in after_onick.upper() and 'AM-999WIFI' not in after_onick.upper():
        if '保护盒' in after_onick or '保护罩' in after_onick:
            return 'AM-999-保护盒'
        elif '不带彩信' in after_onick:
            return 'AM-999-普通版'
        elif '带彩信' in after_onick:
            return 'AM-999-彩信'
        return 'AM-999'
    
    # 特殊处理：AM-999G（区分不同版本）
    if 'AM-999G' in after_onick.upper():
        if 'WIFI' in after_onick.upper() or 'WIFI' in original_title.upper():
            return 'AM-999G-WIFI'
        elif '保护盒' in after_onick or '保护罩' in after_onick:
            return 'AM-999G-保护盒'
        elif '普通版' in after_onick:
            return 'AM-999G-普通版'
        elif '野生动物红外触发相机' in after_onick or '手机APP' in after_onick:
            return 'AM-999G-标准版'
        return 'AM-999G'
    
    # 特殊处理：VP-1200（区分停产和不同版本）
    if 'VP-1200' in after_onick.upper():
        if 'Pro' in after_onick or 'pro' in after_onick:
            code_result = 'VP-1200Pro'
        else:
            code_result = 'VP-1200'
        if '停产' in original_title or '【停产】' in original_title:
            return f"{code_result}-停产"
        return code_result
    
    # 特殊处理：CS-70（区分超二代和二代加）
    if 'CS-70' in after_onick.upper():
        if '超二代' in after_onick:
            return 'CS-70-超二代'
        elif '二代加' in after_onick:
            return 'CS-70-二代'  # 去掉"加"字
        return 'CS-70'
    
    # 特殊处理：LS320（区分带打印和不带打印）
    if 'LS320' in after_onick.upper():
        if '打印' in after_onick:
            return 'LS320-打印'
        return 'LS320'
    
    # 特殊处理：NVG-H三代1倍（区分三代和准三代）
    if 'NVG-H' in after_onick.upper() and '1倍' in after_onick:
        if '准三代' in after_onick:
            return 'NVG-H准三代1倍'
        elif '三代' in after_onick:
            return 'NVG-H三代1倍'
    
    # 特殊处理：停产产品（加上停产标记）
    if '停产' in original_title or '【停产】' in original_title:
        # 先提取基础代码，然后加上-停产后缀
        pass  # 这个会在后面处理
    
    # 特殊处理：NVG-H系列（需要加上倍数和类型来区分）
    if 'NVG-H' in after_onick.upper() or 'NVG-H' in original_title.upper():
        nvg_match = re.search(r'NVG-H([^单双]+?)(\d+倍)', after_onick, re.IGNORECASE)
        if nvg_match:
            type_part = nvg_match.group(1).strip()
            multiple = nvg_match.group(2)
            # 简化类型描述
            if '超二代' in type_part:
                type_code = '超二代'
            elif '三代' in type_part:
                type_code = '三代'
            elif '准三代' in type_part:
                type_code = '准三代'
            else:
                type_code = ''
            return f"NVG-H{type_code}{multiple}"
        # 如果没有倍数信息，返回基础型号
        return 'NVG-H'
    
    # 特殊处理：RE350LRF（区分是否支持4G图传）
    if 'RE350LRF' in after_onick.upper():
        if '4G图传' in after_onick or '4G' in after_onick:
            return 'RE350LRF-4G'
        code_result = 'RE350LRF'
        if '停产' in original_title or '【停产】' in original_title:
            return f"{code_result}-停产"
        return code_result
    
    # 特殊处理：RE45L（优先处理，避免被RE45拦截）
    if 'RE45L' in after_onick.upper():
        return 'RE45L'
    
    # 特殊处理：RE45（区分是否带录像功能和停产）
    if 'RE45' in after_onick.upper():
        if '带录像功能' in after_onick or '（带录像功能）' in after_onick:
            return 'RE45-录像'
        code_result = 'RE45'
        if '停产' in original_title or '【停产】' in original_title:
            return f"{code_result}-停产"
        return code_result
    
    # 特殊处理：RE60（区分停产）
    if 'RE60' in after_onick.upper():
        code_result = 'RE60'
        if '停产' in original_title or '【停产】' in original_title:
            return f"{code_result}-停产"
        return code_result
    
    # 特殊处理：RE380（区分测距版和普通版）
    if 'RE380' in after_onick.upper():
        if '测距版' in after_onick:
            return 'RE380-测距版'
        return 'RE380'
    
    # 特殊处理：RE680（区分测距版和普通版）
    if 'RE680' in after_onick.upper():
        if '测距版' in after_onick:
            return 'RE680-测距版'
        return 'RE680'
    
    # 特殊处理：RE650（区分不同版本）
    if 'RE650' in after_onick.upper():
        if '50mm镜头' in after_onick or '50mm' in after_onick:
            return 'RE650-50mm'
        elif '五光' in after_onick:
            return 'RE650-五光'
        return 'RE650'
    
    # 模式1: 字母+连字符+数字或字母+数字（如 AM-58, AM-999G, CS-55, NVG-30, NVG-D2, VP-1200Pro）
    # 优先匹配这个模式，因为它更具体
    # 注意：要匹配完整的型号，如NVG-D2而不是只匹配D2，AM-880而不是4G
    # 支持两种格式：字母-数字 和 字母-字母数字（如NVG-D2）
    pattern1a = r'^([A-Za-z]+-[A-Za-z]\d+[A-Za-z0-9]*(?:[Pp]ro)?)'  # NVG-D2格式
    pattern1b = r'^([A-Za-z]+-\d+[A-Za-z0-9]*(?:[Pp]ro)?)'  # AM-58格式
    match = re.match(pattern1a, after_onick) or re.match(pattern1b, after_onick)
    if match:
        code = match.group(1)
        remaining = after_onick[len(code):]
        # 如果后面是空格、中文或特定字符，说明是完整的型号
        # 注意：不能因为后面有"彩信版4G"就停止匹配，应该匹配完整的AM-880
        # 扩展允许的字符列表，包括更多中文字符
        if not remaining or remaining[0] in [' ', '，', '、', '（', '(', '带', '的', '版', '型', 'WIFI', 'wifi', '保护盒', '超', '三', '二', '彩', '信', 'G', '红', '外', '触', '发', '相', '机']:
            # 特殊处理：AM-mini
            if code.upper().startswith('AM-MINI'):
                return 'AM-mini'
            code_result = code if 'Pro' in code or 'pro' in code else code.upper()
            # 特殊处理：停产产品
            if '停产' in original_title or '【停产】' in original_title:
                return f"{code_result}-停产"
            return code_result
    
    # 模式5: 系列名称+规格（如 极目10x42, 黑鹰系列10x56ED, VISTAS极目10X56）
    # 优先处理系列名称，这个要在模式2、3、4之前处理，避免误匹配
    series_patterns = [
        r'(VISTAS极目\d+[xX]\d+[A-Za-z]*)',
        r'(极目\d+[-xX]\d+[xX]?\d+[A-Za-z]*)',  # 支持极目10-30x50这种格式
        r'(黑鹰系列?\d+[xX]\d+[A-Za-z]*)',  # 支持黑鹰10x50ED（没有"系列"字样）
        r'(天眼系列\d+[-xX]?\d+[xX]?\d+[A-Za-z]*)',
        r'(侦察兵系列?\d+[-xX]?\d+[xX]?\d+[A-Za-z]*)',  # 支持侦察兵系列20-60x80ED这种格式
        r'(侦察兵\d+[xX]?\d+[A-Za-z]*)',  # 支持侦察兵7515这种格式
        r'(旅行者\d+[xX]\d+[A-Za-z]*)',
    ]
    for pattern in series_patterns:
        match = re.search(pattern, after_onick)
        if match:
            code = match.group(1).replace(' ', '').replace('系列', '')
            return code
    
    # 特殊处理：黑鹰系列（没有"系列"字样，直接是"黑鹰10x50ED"）
    if '黑鹰' in after_onick and re.search(r'黑鹰\d+[xX]\d+[A-Za-z]+', after_onick):
        match = re.search(r'(黑鹰\d+[xX]\d+[A-Za-z]+)', after_onick)
        if match:
            return match.group(1)
    
    # 模式2: 字母+数字组合（如 RE60, RE350LRF, RE380, BD80ED, RE45L）
    # 注意：要匹配完整的字母前缀，不能只匹配部分
    pattern2 = r'^([A-Za-z]{2,}\d+[A-Za-z0-9]*)'
    match = re.match(pattern2, after_onick)
    if match:
        code = match.group(1)
        remaining = after_onick[len(code):]
        # 验证：如果后面是空格、中文或特定字符，说明是完整的型号
        if not remaining or remaining[0] in [' ', '，', '、', '（', '(', '带', '的', '版', '型', '测距', '激光', '单目', '双目', '手持', '（']:
            code_upper = code.upper()
            # 特殊处理：停产产品
            if '停产' in original_title or '【停产】' in original_title:
                return f"{code_upper}-停产"
            return code_upper
    
    # 模式3: 数字+字母组合（如 1000LH, 12000CI, 1000LHB）
    # 注意：要避免匹配到"4G"这种短代码，应该优先匹配前面的完整型号
    pattern3 = r'^(\d+[A-Za-z]+[A-Za-z0-9]*)'
    match = re.match(pattern3, after_onick)
    if match:
        code = match.group(1)
        # 如果匹配到的是很短的代码（如"4G"），且前面可能有完整的型号，需要检查
        if len(code) <= 3 and re.search(r'[A-Za-z]+-\d+', after_onick):
            # 可能前面有完整的型号，跳过这个匹配，继续后面的处理
            pass
        else:
            remaining = after_onick[len(code):]
            if not remaining or remaining[0] in [' ', '，', '、', '（', '(', '带', '的', '版', '型']:
                code_upper = code.upper()
                # 特殊处理：停产产品
                if '停产' in original_title or '【停产】' in original_title:
                    return f"{code_upper}-停产"
                return code_upper
    
    # 模式4: 纯数字开头但后面有特殊字符（如 20-60x82ED）
    # 注意：如果前面有系列名称（如"极目"），应该在模式5中处理，这里只处理没有系列名称的情况
    pattern4 = r'^(\d+[-xX]\d+[A-Za-z]+)'
    match = re.match(pattern4, after_onick)
    if match:
        code = match.group(1)
        # 检查前面是否有系列名称，如果有则跳过
        if not re.search(r'(极目|黑鹰|天眼|侦察兵|旅行者|炫彩)', after_onick[:match.start()]):
            return code.upper()
    
    # 模式6: 炫彩系列（需要区分颜色）
    if '炫彩系列' in after_onick:
        color_match = re.search(r'炫彩系列\s*(\d+[xX]\d+)\s*([^高]+?)(?=轻|高|$)', after_onick)
        if color_match:
            size = color_match.group(1)
            color = color_match.group(2).strip()
            # 提取颜色关键词
            if '动感橙' in color or '橙' in color:
                return f'炫彩{size}橙'
            elif '仙女粉' in color or '粉' in color:
                return f'炫彩{size}粉'
            else:
                return f'炫彩{size}'
    
    # 模式7: 特殊格式（如 Pocket10x42）
    pattern7 = r'^([A-Za-z]+\d+[xX]\d+[A-Za-z]*)'
    match = re.match(pattern7, after_onick)
    if match:
        code = match.group(1)
        remaining = after_onick[len(code):]
        if not remaining or remaining[0] in [' ', '，', '、', '（', '(', '小', '数']:
            return code.upper()
    
    # 模式8: 单个字母+数字（如 S75）
    pattern8 = r'^([A-Za-z]\d+[A-Za-z]*)'
    match = re.match(pattern8, after_onick)
    if match:
        code = match.group(1)
        remaining = after_onick[len(code):]
        if not remaining or remaining[0] in [' ', '，', '、', '（', '(', '数', '码']:
            return code.upper()
    
    # 如果以上模式都不匹配，尝试直接提取
    return extract_code_direct(after_onick)


def extract_base_code(text):
    """提取基础型号代码（用于保护盒等特殊情况）"""
    text = text.strip()
    
    # 模式1: 字母+连字符+数字
    pattern1 = r'([A-Za-z]+-\d+[A-Za-z0-9]*)'
    match = re.search(pattern1, text)
    if match:
        return match.group(1).upper()
    
    # 模式2: 字母+数字
    pattern2 = r'([A-Za-z]{2,}\d+[A-Za-z0-9]*)'
    match = re.search(pattern2, text)
    if match:
        return match.group(1).upper()
    
    # 模式3: 数字+字母
    pattern3 = r'(\d+[A-Za-z]+[A-Za-z0-9]*)'
    match = re.search(pattern3, text)
    if match:
        return match.group(1).upper()
    
    return None


def extract_code_direct(text):
    """直接从文本中提取可能的型号代码"""
    text = text.strip()
    
    # 尝试提取第一个可能的型号代码
    patterns = [
        r'(\d+[A-Za-z]+[A-Za-z0-9]*)',  # 数字+字母
        r'([A-Za-z]+-\d+[A-Za-z0-9]*)',  # 字母-数字
        r'([A-Za-z]+\d+[A-Za-z0-9]*)',  # 字母+数字
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(1).upper()
    
    # 如果还是找不到，返回前10个字符作为代码（去除空格）
    code = re.sub(r'\s+', '', text[:15])
    return code if code else "UNKNOWN"


def process_product_list(input_file, output_file_tsv, output_file_csv):
    """处理商品列表文件"""
    results = []
    
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    for line_num, line in enumerate(lines, 1):
        title = line.strip()
        if not title:
            continue
        
        code = extract_product_code(title)
        results.append({
            'line': line_num,
            'title': title,
            'code': code
        })
    
    # 写入TSV结果文件（保持向后兼容）
    with open(output_file_tsv, 'w', encoding='utf-8') as f:
        f.write("行号\t商品标题\t唯一识别码\n")
        for result in results:
            f.write(f"{result['line']}\t{result['title']}\t{result['code']}\n")
    
    # 写入CSV结果文件
    with open(output_file_csv, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        # 写入表头
        writer.writerow(['行号', '商品标题', '唯一识别码'])
        # 写入数据
        for result in results:
            writer.writerow([result['line'], result['title'], result['code']])
    
    return results


if __name__ == '__main__':
    # 获取脚本所在目录的父目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    base_dir = os.path.dirname(script_dir)
    
    input_file = os.path.join(base_dir, 'text', '商品列表.txt')
    output_file_tsv = os.path.join(base_dir, 'result', '提取结果.txt')
    output_file_csv = os.path.join(base_dir, 'result', '提取结果.csv')
    
    print(f"读取文件: {input_file}")
    print(f"输出文件(TSV): {output_file_tsv}")
    print(f"输出文件(CSV): {output_file_csv}")
    
    results = process_product_list(input_file, output_file_tsv, output_file_csv)
    
    print(f"\n处理完成！共处理 {len(results)} 条商品记录")
    print(f"TSV结果已保存到: {output_file_tsv}")
    print(f"CSV结果已保存到: {output_file_csv}")
