import java.util.List;

/** Prices one order: line totals, a bulk discount, then tax. Run: java OrderTotal.java */
public class OrderTotal {
    record Line(String sku, int qty, long unitCents) {}

    static long subtotal(List<Line> lines) {
        long sum = 0;
        for (Line l : lines) {
            sum += l.qty() * l.unitCents();
        }
        return sum;
    }

    static long discount(long subtotalCents, int items) {
        if (items >= 10) {
            return subtotalCents / 10; // 10% off ten or more items
        }
        return 0;
    }

    static long tax(long cents, int basisPoints) {
        return Math.round(cents * basisPoints / 10_000.0);
    }

    static long total(List<Line> lines) {
        long sub = subtotal(lines);
        int items = lines.stream().mapToInt(Line::qty).sum();
        long afterDiscount = sub - discount(sub, items);
        return afterDiscount + tax(afterDiscount, 825);
    }

    public static void main(String[] args) {
        List<Line> order = List.of(new Line("pen", 8, 150), new Line("pad", 3, 425));
        System.out.println(total(order));
    }
}
