from django.test import TestCase

# Create your tests here.
"""
<div>
  <!-- Page Title -->
  <h5 class="card-title mb-4 text-center" style="color:azure">All Classes</h5>

  <!-- Staff Table -->
  <div class="card shadow-lg border-0 rounded-3">
    <div class="card-body">


      <!-- Scrollable Table -->
      <div class="table-responsive" style="max-height: 200px; overflow-y: auto;  max-width: 1200px; overflow-x: auto;">
        <table class="table table-hover table-bordered align-middle">
          <thead class="table-dark" style="position: sticky; top: 0; z-index: 2;">
            <tr>
                <th class="student-name-cell"><i class="bi bi-person-fill me-2"></i>Student Name</th>
                <th>ID</th>
                {% for d in date_list %}
                    <th class="{% if d == today %}today-column{% endif %} {% if d in sundays %}sunday-col{% endif %}">
                        {{ d.day }}<br>
                        <small>{{ d|date:"D" }}</small>
                    </th>
                {% endfor %}
                <th>Present Days</th>
            </tr>
        </thead>
        <tbody>
            {% for row in grid %}
                <tr>
                    <td class="student-name-cell">
                        <div class="fw-bold">{{ row.student.first_name }} {{ row.student.last_name }}</div>
                    </td>
                    <td>{{ row.student.id }}</td>
                    {% for d, cell in row.date_cells %}
                        <td class="{% if d == today %}today-column{% endif %} {% if d in sundays %}sunday-col{% endif %}">
                            {% if d in sundays %}
                                <span class="text-muted"></span>
                            {% else %}
                                {% if cell %}
                                    {% if cell.status == "P" %}
                                        <span class="status-badge status-present">P</span>
                                    {% elif cell.status == "A" %}
                                        <span class="status-badge status-absent">A</span>
                                    {% elif cell.status == "L" %}
                                        <span class="status-badge status-leave">L</span>
                                    {% endif %}
                                {% else %}
                                    {% if d == today %}
                                        <select class="form-select smart-select" name="att{{ row.student.id }}_{{ d.day }}" onchange="showSelection(this)">
                                            <option value="" selected>-</option>
                                            <option value="P">Present</option>
                                            <option value="A">Absent</option>
                                            <option value="L">Leave</option>
                                        </select>
                                        <span class="status-preview"></span>
                                    {% else %}
                                        <span class="text-muted">-</span>
                                    {% endif %}
                                {% endif %}
                            {% endif %}
                        </td>
                    {% endfor %}
                    <td class="text-center">{{ row.present_ratio }}</td>
                </tr>
            {% empty %}
                <tr>
                    <td colspan="{{ date_list|length|add:2 }}" class="text-center text-muted py-4">
                        <i class="bi bi-person-x fs-1 mb-2"></i><br>
                        No students found in this class.
                    </td>
                </tr>
            {% endfor %}
        </tbody>
    </table>
</div>
</div>
</div>
</div>


    <!-- <form method="post" id="attendanceForm">
        <input type="hidden" name="csrfmiddlewaretoken" value="{{ csrf_token }}">
        <input type="hidden" name="month" value="{{ month }}">
        <input type="hidden" name="year" value="{{ year }}">
        
        <div class="table-responsive-container" style="max-height: 450px; overflow-y: auto;">
            <table class="table smart-table mb-0">
                <thead>
                    <tr>
                        <th class="student-name-cell"><i class="bi bi-person-fill me-2"></i>Student Name</th>
                        <th>ID</th>
                        {% for d in date_list %}
                            <th class="{% if d == today %}today-column{% endif %} {% if d in sundays %}sunday-col{% endif %}">
                                {{ d.day }}<br>
                                <small>{{ d|date:"D" }}</small>
                            </th>
                        {% endfor %}
                        <th>Present Days</th>
                    </tr>
                </thead>
                <tbody>
                    {% for row in grid %}
                        <tr>
                            <td class="student-name-cell">
                                <div class="fw-bold">{{ row.student.first_name }} {{ row.student.last_name }}</div>
                            </td>
                            <td>{{ row.student.id }}</td>
                            {% for d, cell in row.date_cells %}
                                <td class="{% if d == today %}today-column{% endif %} {% if d in sundays %}sunday-col{% endif %}">
                                    {% if d in sundays %}
                                        <span class="text-muted"></span>
                                    {% else %}
                                        {% comment %} Check if attendance is already marked for this date {% endcomment %}
                                        {% if cell %}
                                            {% comment %} Attendance is marked - show the status badge {% endcomment %}
                                            {% if cell.status == "P" %}
                                                <span class="status-badge status-present">P</span>
                                            {% elif cell.status == "A" %}
                                                <span class="status-badge status-absent">A</span>
                                            {% elif cell.status == "L" %}
                                                <span class="status-badge status-leave">L</span>
                                            {% endif %}
                                        {% else %}
                                            {% comment %} No attendance marked {% endcomment %}
                                            {% if d == today %}
                                                {% comment %} Today - show dropdown for marking attendance {% endcomment %}
                                                <select class="form-select smart-select" name="att{{ row.student.id }}_{{ d.day }}" onchange="showSelection(this)">
                                                    <option value="" selected>-</option>
                                                    <option value="P">Present</option>
                                                    <option value="A">Absent</option>
                                                    <option value="L">Leave</option>
                                                </select>
                                                <span class="status-preview"></span>
                                            {% elif d < today %}
                                                {% comment %} Past date with no attendance - show dash {% endcomment %}
                                                <span class="text-muted">-</span>
                                            {% else %}
                                                {% comment %} Future date - show dash {% endcomment %}
                                                <span class="text-muted">-</span>
                                            {% endif %}
                                        {% endif %}
                                    {% endif %}
                                </td>
                            {% endfor %}
                            <td class="text-center">{{ row.present_ratio }}</td>
                        </tr>
                    {% empty %}
                        <tr>
                            <td colspan="{{ date_list|length|add:1 }}" class="text-center text-muted py-4">
                                <i class="bi bi-person-x fs-1 mb-2"></i><br>
                                No students found in this class.
                            </td>
                        </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </form>  -->



"""