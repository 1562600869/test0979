import argparse
import sys
from datetime import date, timedelta
from models import Plant, validate_category, validate_date, VALID_CATEGORIES, WATERING_CYCLES
from storage import GardenStorage


def cmd_add(args):
    if not validate_category(args.category):
        print(f"错误: 类别必须是以下之一: {', '.join(VALID_CATEGORIES)}")
        sys.exit(1)
    if not validate_date(args.sow_date):
        print("错误: 播种日期格式不正确，请使用 YYYY-MM-DD 格式")
        sys.exit(1)
    if not validate_date(args.expected_harvest):
        print("错误: 预计收获日期格式不正确，请使用 YYYY-MM-DD 格式")
        sys.exit(1)

    plant = Plant(
        name=args.name,
        category=args.category,
        plot=args.plot,
        sow_date=args.sow_date,
        expected_harvest=args.expected_harvest
    )
    plant.update_status()

    storage = GardenStorage()
    storage.add_plant(plant)
    print(f"已添加植物: {plant.name} (ID: {plant.id})")
    print(f"  类别: {plant.category}")
    print(f"  位置: {plant.plot}")
    print(f"  播种日期: {plant.sow_date}")
    print(f"  预计收获: {plant.expected_harvest}")
    print(f"  浇水周期: 每{plant.get_watering_cycle()}天一次")


def cmd_water(args):
    storage = GardenStorage()
    plant = storage.get_plant_by_id(args.id)
    if not plant:
        print(f"错误: 未找到 ID 为 {args.id} 的植物")
        sys.exit(1)

    if args.amount <= 0:
        print("错误: 浇水量必须是正整数")
        sys.exit(1)

    water_date = args.date if args.date else date.today().strftime("%Y-%m-%d")
    if not validate_date(water_date):
        print("错误: 日期格式不正确，请使用 YYYY-MM-DD 格式")
        sys.exit(1)

    plant.add_water_record(water_date, args.amount)
    storage.update_plant(plant)
    print(f"已记录浇水: {plant.name} (ID: {plant.id})")
    print(f"  日期: {water_date}")
    print(f"  水量: {args.amount} ml")


def cmd_harvest(args):
    storage = GardenStorage()
    plant = storage.get_plant_by_id(args.id)
    if not plant:
        print(f"错误: 未找到 ID 为 {args.id} 的植物")
        sys.exit(1)

    harvest_date = args.date if args.date else date.today().strftime("%Y-%m-%d")
    if not validate_date(harvest_date):
        print("错误: 日期格式不正确，请使用 YYYY-MM-DD 格式")
        sys.exit(1)

    plant.add_harvest_record(harvest_date, args.weight, args.notes or "")
    storage.update_plant(plant)
    print(f"已记录收获: {plant.name} (ID: {plant.id})")
    print(f"  日期: {harvest_date}")
    print(f"  重量: {args.weight} 克")
    if args.notes:
        print(f"  备注: {args.notes}")


def cmd_status(args):
    storage = GardenStorage()
    plants = storage.get_all_plants()

    if not plants:
        print("暂无植物记录")
        return

    print(f"{'ID':<10} {'名称':<10} {'类别':<6} {'位置':<12} {'状态':<8} {'播种日期':<12} {'预计收获':<12}")
    print("-" * 75)
    for plant in plants:
        plant.update_status()
        print(f"{plant.id:<10} {plant.name:<10} {plant.category:<6} {plant.plot:<12} {plant.status:<8} {plant.sow_date:<12} {plant.expected_harvest:<12}")


def cmd_schedule(args):
    storage = GardenStorage()
    plants = storage.get_all_plants()

    if not plants:
        print("暂无植物记录")
        return

    today = date.today()
    never_watered = []
    upcoming = []

    for plant in plants:
        if plant.status in ["已收获", "失败"]:
            continue
        if not plant.water_records:
            never_watered.append(plant)
            continue
        for day_offset in range(7):
            target_date = today + timedelta(days=day_offset)
            if plant.needs_watering(target_date):
                upcoming.append((target_date, plant, day_offset))
                break

    if not never_watered and not upcoming:
        print("未来7天没有需要浇水的植物")
        return

    print(f"未来7天浇水计划:")
    print(f"{'日期':<12} {'ID':<10} {'名称':<10} {'类别':<6} {'位置':<12} {'状态':<12}")
    print("-" * 70)

    for plant in never_watered:
        print(f"{'立即浇水':<12} {plant.id:<10} {plant.name:<10} {plant.category:<6} {plant.plot:<12} 从未浇水")

    upcoming.sort(key=lambda x: x[0])
    for target_date, plant, days in upcoming:
        date_str = target_date.strftime("%Y-%m-%d")
        day_label = "今天" if days == 0 else f"明天" if days == 1 else f"{days}天后"
        print(f"{date_str:<12} {plant.id:<10} {plant.name:<10} {plant.category:<6} {plant.plot:<12} 每{plant.get_watering_cycle()}天")


def main():
    parser = argparse.ArgumentParser(description="家庭园艺种植计划管理工具")
    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    add_parser = subparsers.add_parser("add", help="添加新植物")
    add_parser.add_argument("name", help="植物名称")
    add_parser.add_argument("--category", required=True, choices=VALID_CATEGORIES, help=f"类别: {', '.join(VALID_CATEGORIES)}")
    add_parser.add_argument("--plot", required=True, help="种植位置")
    add_parser.add_argument("--sow-date", required=True, help="播种日期 (YYYY-MM-DD)")
    add_parser.add_argument("--expected-harvest", required=True, help="预计收获日期 (YYYY-MM-DD)")

    water_parser = subparsers.add_parser("water", help="记录浇水")
    water_parser.add_argument("id", help="植物ID")
    water_parser.add_argument("--date", help="浇水日期 (YYYY-MM-DD)，默认为今天")
    water_parser.add_argument("--amount", type=int, default=500, help="浇水量 (ml)")

    harvest_parser = subparsers.add_parser("harvest", help="记录收获")
    harvest_parser.add_argument("id", help="植物ID")
    harvest_parser.add_argument("--date", help="收获日期 (YYYY-MM-DD)，默认为今天")
    harvest_parser.add_argument("--weight", type=int, required=True, help="收获重量 (克)")
    harvest_parser.add_argument("--notes", help="备注")

    subparsers.add_parser("status", help="显示所有植物状态")
    subparsers.add_parser("schedule", help="显示未来7天浇水计划")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    if args.command == "add":
        cmd_add(args)
    elif args.command == "water":
        cmd_water(args)
    elif args.command == "harvest":
        cmd_harvest(args)
    elif args.command == "status":
        cmd_status(args)
    elif args.command == "schedule":
        cmd_schedule(args)


if __name__ == "__main__":
    main()
