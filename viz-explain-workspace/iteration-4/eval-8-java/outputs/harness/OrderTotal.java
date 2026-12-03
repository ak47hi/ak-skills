import java.util.List;

/** Prices one order: line totals, a bulk discount, then tax. Run: java OrderTotal.java */
public class OrderTotal {
    record Line(String sku, int qty, long unitCents) {}

    static long subtotal(List<Line> lines) {
        long sum = 0;
        for (Line l : lines) {
            sum += l.qty() * l.unitCents();
            System.err.println("@viz line " + "{\"sku\":\"" + l.sku() + "\",\"qty\":" + l.qty() + ",\"unitCents\":" + l.unitCents() + ",\"lineCents\":" + (l.qty() * l.unitCents()) + ",\"running\":" + sum + "}");
        }
        System.err.println("@viz subtotal_loop " + sum);
        return sum;
    }

    static long discount(long subtotalCents, int items) {
        if (items >= 10) {
            return subtotalCents / 10; // 10% off ten or more items
        }
        return 0;
    }

    static long tax(long cents, int basisPoints) {
        long t = Math.round(cents * basisPoints / 10_000.0);
        System.err.println("@viz tax_out " + t);
        return t;
    }

    static long total(List<Line> lines) {
        long sub = subtotal(lines);
        int items = lines.stream().mapToInt(Line::qty).sum();
        System.err.println("@viz items " + items);
        long disc = discount(sub, items);
        System.err.println("@viz discount " + disc);
        long afterDiscount = sub - disc;
        System.err.println("@viz after_discount " + afterDiscount);
        long tx = tax(afterDiscount, 825);
        System.err.println("@viz tax " + tx);
        return afterDiscount + tx;
    }

    public static void main(String[] args) {
        List<Line> order = List.of(new Line("pen", 8, 150), new Line("pad", 3, 425));
        System.out.println(total(order));
    }
}
